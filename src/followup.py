"""Selection, scoring and policy comparison for the follow-up validation (notebook 10).

Reference answers are used only to score, never to answer or to approve.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from .consensus import verify_consensus
from .metrics import numeric_value
from .verification import verify_answer
from .verification_v2 import verify_multilayout
from .verification_v3 import verify_multilayout_v3

TYPES = ("invoice", "offer", "contract")
MONEY_FIELDS = ("total", "vat", "kdv", "tax", "amount", "tutar", "price", "subtotal", "bedel",
                "quantity")
POLICIES = ("always_accept", "format_gate", "single_layout", "multi_layout_v2",
            "v2_label_fix_only", "v2_sign_check_only", "multi_layout_v3", "consensus")


def used_document_ids(results_dir) -> set[str]:
    """Every document that already appears in a committed result file."""
    used = set()
    for path in Path(results_dir).rglob("*.csv"):
        with open(path, encoding="utf-8-sig", newline="") as handle:
            used.update(row["document_id"] for row in csv.DictReader(handle)
                        if row.get("document_id"))
    return used


def select_questions(rows, offset: int, docs_per_type: int, per_document: int = 2) -> list[dict]:
    """Same selection rule as the held-out test, applied to later documents."""
    by_document = defaultdict(list)
    for row in rows:
        if all(key in row for key in ("question", "answer", "document_id", "image_path")):
            by_document[(row.get("document_type"), row["document_id"])].append(row)
    selected = []
    for kind in TYPES:
        keys = sorted(key for key in by_document if key[0] == kind)[offset:offset + docs_per_type]
        if len(keys) < docs_per_type:
            raise RuntimeError(f"Only {len(keys)} unused {kind} documents, need {docs_per_type}")
        for key in keys:
            pool = by_document[key]
            money = [row for row in pool
                     if any(term in str(row.get("field", "")).lower() for term in MONEY_FIELDS)]
            rest = [row for row in pool if row not in money]
            selected.extend((money + rest)[:per_document])
    return selected


def mismatched_pages(selected) -> dict:
    """Pair every question with the next document of the same type.

    Returns {(document_id, field): row of the shown document for the same field}.
    """
    index = {(row["document_id"], row["field"]): row for row in selected}
    pairs = {}
    for kind in TYPES:
        documents = sorted({row["document_id"] for row in selected
                            if row["document_type"] == kind})
        following = dict(zip(documents, documents[1:] + documents[:1]))
        for row in selected:
            if row["document_type"] == kind:
                shown = index.get((following[row["document_id"]], row["field"]))
                if shown is not None and not same_amount(shown["answer"], row["answer"]):
                    pairs[(row["document_id"], row["field"])] = shown
    return pairs


def same_amount(reference, prediction) -> bool:
    left, right = numeric_value(reference), numeric_value(prediction)
    return left is not None and right is not None and abs(left - right) <= Decimal("0.01")


def policy_decisions(question: str, answer: str, ocr_answer: str, image_answer: str,
                     views: dict[int, str]) -> dict[str, dict]:
    """Decision of every approval policy for one answer."""
    def multi(label_fix, sign_check):
        return verify_multilayout_v3(question, answer, views, label_fix=label_fix,
                                     sign_check=sign_check)
    readable = numeric_value(answer) is not None
    return {
        "always_accept": {"decision": "supported", "reason": "no_check"},
        "format_gate": {"decision": "supported" if readable else "insufficient_evidence",
                        "reason": "one_amount" if readable else "unparseable_answer"},
        "single_layout": verify_answer(question, answer, views[3]),
        "multi_layout_v2": verify_multilayout(question, answer, views),
        "v2_label_fix_only": multi(True, False),
        "v2_sign_check_only": multi(False, True),
        "multi_layout_v3": multi(True, True),
        "consensus": verify_consensus(ocr_answer, image_answer),
    }


def policy_counts(rows) -> dict:
    """Count what one policy did with a list of {'decision', 'correct'} rows."""
    rows = list(rows)
    def count(decision, correct):
        return sum(row["decision"] == decision and bool(row["correct"]) == correct for row in rows)
    return {
        "answers": len(rows),
        "approved_correct": count("supported", True),
        "approved_wrong": count("supported", False),
        "contradicted_correct": count("contradicted", True),
        "contradicted_wrong": count("contradicted", False),
        "withheld_correct": count("insufficient_evidence", True),
        "withheld_wrong": count("insufficient_evidence", False),
    }
