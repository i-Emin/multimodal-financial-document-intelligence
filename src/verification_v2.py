"""Conservative multi-layout OCR evidence check.

PSM 3 and 6 can share errors; a decision requires agreement with PSM 11.
Ground truth and dataset field labels are not inputs.
"""
from __future__ import annotations

from decimal import Decimal
from .metrics import numeric_value
from .verification import _AMOUNT, _fold, _labels_for_question


def _first_labeled_amount(question: str, text: str) -> dict:
    labels = ("toplam kdv",) if "toplam kdv" in _fold(question) else _labels_for_question(question)
    if not labels:
        return {"status": "unsupported_question", "amount": None, "span": None}
    lines = [line.strip() for line in str(text or "").splitlines() if line.strip()]
    for index, line in enumerate(lines):
        folded = _fold(line)
        if not any(_fold(label) in folded for label in labels):
            continue
        # Prefer the first field summary. In sparse OCR the amount is on the next
        # nonblank line; do not cross a second heading to borrow an unrelated value.
        for span in (line, lines[index + 1] if index + 1 < len(lines) else ""):
            matches = _AMOUNT.findall(span)
            if matches:
                amounts = {numeric_value(m) for m in matches}
                amounts.discard(None)
                if len(amounts) == 1:
                    return {"status": "found", "amount": str(next(iter(amounts))), "span": span}
                return {"status": "ambiguous_evidence", "amount": None, "span": None}
            if span != line:
                break
        return {"status": "no_evidence", "amount": None, "span": None}
    return {"status": "no_evidence", "amount": None, "span": None}


def verify_multilayout(question: str, prediction: str, ocr_by_psm: dict[int, str],
                       tolerance: Decimal = Decimal("0.01")) -> dict:
    """Require PSM 11 and at least one other PSM to agree without conflicts."""
    sources = {int(psm): _first_labeled_amount(question, text)
               for psm, text in ocr_by_psm.items()}
    found = {psm: Decimal(result["amount"]) for psm, result in sources.items()
             if result["status"] == "found"}
    parsed = numeric_value(prediction)
    if parsed is None:
        decision, reason = "insufficient_evidence", "unparseable_answer"
    elif len(set(found.values())) > 1:
        decision, reason = "insufficient_evidence", "ocr_disagreement"
    elif 11 not in found or len(found) < 2:
        decision, reason = "insufficient_evidence", "uncorroborated_ocr"
    else:
        observed = next(iter(found.values()))
        decision = "supported" if abs(parsed - observed) <= tolerance else "contradicted"
        reason = "amount_matches" if decision == "supported" else "amount_conflict"
    return {
        "decision": decision, "reason": reason,
        "evidence_amount": str(next(iter(found.values()))) if found and len(set(found.values())) == 1 else None,
        "sources": {psm: result for psm, result in sources.items()},
    }
