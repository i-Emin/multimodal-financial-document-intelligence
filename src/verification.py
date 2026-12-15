"""Question-conditioned OCR evidence check for Turkish monetary answers.

The verifier sees only the user question, model answer, and OCR text.
Ground-truth answers and dataset field labels are used only in evaluation.
"""
from __future__ import annotations

import re
import unicodedata
from decimal import Decimal
from typing import Optional

from .metrics import numeric_value

QUESTION_LABELS = (
    (("toplam kdv", "kdv tutar"), ("toplam kdv", "kdv tutar", "kdv toplam")),
    (("ödenecek tutar", "odenecek tutar"), ("ödenecek tutar", "odenecek tutar", "genel toplam")),
    (("ara toplam",), ("ara toplam", "aratoplam")),
    (("toplam iskonto", "iskonto tutar"), ("toplam iskonto", "iskonto tutar")),
    (("sözleşme bedeli", "sozlesme bedeli"), ("sözleşme bedeli", "sozlesme bedeli")),
    (("cezai şart tutarı", "cezai sart tutari"), ("cezai şart", "cezai sart")),
)
_AMOUNT = re.compile(r"(?<!\d)[+-]?\d[\d.,]*,\d{1,2}(?!\d)")


def _fold(text: str) -> str:
    value = unicodedata.normalize("NFKC", str(text)).casefold()
    return " ".join(value.split())


def _labels_for_question(question: str) -> tuple[str, ...]:
    q = _fold(question)
    for triggers, labels in QUESTION_LABELS:
        if any(_fold(term) in q for term in triggers):
            return labels
    return ()


def extract_evidence(question: str, ocr_text: str) -> dict:
    """Find one unambiguous monetary value beside a question-relevant label."""
    labels = _labels_for_question(question)
    if not labels:
        return {"status": "unsupported_question", "amount": None, "span": None}
    lines = str(ocr_text or "").splitlines()
    candidates = []
    for index, line in enumerate(lines):
        if not any(_fold(label) in _fold(line) for label in labels):
            continue
        # Same line first; otherwise the next line, as in a two-column OCR layout.
        for span in (line, lines[index + 1] if index + 1 < len(lines) else ""):
            matches = _AMOUNT.findall(span)
            if matches:
                for match in matches:
                    amount = numeric_value(match)
                    if amount is not None:
                        candidates.append((amount, span.strip()))
                break
    unique = {amount for amount, _ in candidates}
    if not unique:
        return {"status": "no_evidence", "amount": None, "span": None}
    if len(unique) > 1:
        return {"status": "ambiguous_evidence", "amount": None, "span": None}
    amount, span = candidates[0]
    return {"status": "found", "amount": str(amount), "span": span}


def verify_answer(question: str, prediction: str, ocr_text: str,
                  tolerance: Decimal = Decimal("0.01")) -> dict:
    """Return supported, contradicted, or insufficient_evidence."""
    evidence = extract_evidence(question, ocr_text)
    predicted = numeric_value(prediction)
    if evidence["status"] != "found" or predicted is None:
        return {
            "decision": "insufficient_evidence",
            "reason": evidence["status"] if predicted is not None else "unparseable_answer",
            "evidence_amount": evidence["amount"],
            "evidence_span": evidence["span"],
        }
    observed = Decimal(evidence["amount"])
    return {
        "decision": "supported" if abs(predicted - observed) <= tolerance else "contradicted",
        "reason": "amount_matches" if abs(predicted - observed) <= tolerance else "amount_conflict",
        "evidence_amount": evidence["amount"],
        "evidence_span": evidence["span"],
    }
