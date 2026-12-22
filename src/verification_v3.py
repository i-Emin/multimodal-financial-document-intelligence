"""Multi-layout OCR evidence check with two repairs, written after the held-out test.

It keeps the decision logic of verification_v2 and changes only how evidence is read:

1. label_fix: "Toplam İskonto" now matches "toplam iskonto". str.casefold() turns the
   dotted capital İ into "i" plus a combining dot, so version 2 never matched it.
2. sign_check: OCR often reads the lira sign as a leading digit (₺12.355,89 becomes
   512.355,89). An amount counts as evidence only if a currency mark, or the character
   OCR put in its place, is visible beside it.

verification.py and verification_v2.py stay as they were for the held-out test.
Ground truth and dataset field labels are not inputs.
"""
from __future__ import annotations

import re
import unicodedata
from decimal import Decimal

from .metrics import numeric_value
from .verification import _AMOUNT, _fold, QUESTION_LABELS

_GROUPED = re.compile(r"\d{1,3}(?:\.\d{3})*,\d{2}")
_EXTRA_DIGIT = re.compile(r"\d{4}(?:\.\d{3})+,\d{2}")
_CURRENCY_BEFORE = re.compile(r"(?:₺|\bTL|\bTRY)\s*$")
_CURRENCY_AFTER = re.compile(r"\s*(?:₺|TL\b|TRY\b)")
# One or two characters glued to the first digit, e.g. "»", "v" or "t".
_RESIDUE = re.compile(r"(?:^|\s)\S?[^\s\d.,:;=()\[\]|/'\"+-]$")


def fold_turkish(text: str) -> str:
    """Casefold without splitting the dotted capital İ into two characters."""
    value = unicodedata.normalize("NFKC", str(text)).replace("\u0130", "i").casefold()
    return " ".join(value.split())


def currency_mark_visible(before: str, after: str) -> bool:
    """True if a lira sign, TL/TRY, or an OCR residue of the sign touches the amount."""
    return bool(_CURRENCY_BEFORE.search(before) or _CURRENCY_AFTER.match(after)
                or _RESIDUE.search(before))


def read_amount(before: str, token: str, after: str) -> dict:
    """Interpret one printed amount; refuse it when its first digit may be the lira sign."""
    if currency_mark_visible(before, after):
        if _GROUPED.fullmatch(token):
            return {"status": "found", "amount": str(numeric_value(token)), "repair": None}
        return {"status": "malformed_amount", "amount": None, "repair": None}
    if _EXTRA_DIGIT.fullmatch(token):
        # 5889.097,49 is not a valid grouping, so the first digit is the sign.
        return {"status": "found", "amount": str(numeric_value(token[1:])),
                "repair": "sign_digit_removed"}
    status = "unresolved_currency_sign" if _GROUPED.fullmatch(token) else "malformed_amount"
    return {"status": status, "amount": None, "repair": None}


def labeled_amount(question: str, text: str, label_fix: bool = True,
                   sign_check: bool = True) -> dict:
    """Find the first question-relevant label and the amount beside or below it."""
    fold = fold_turkish if label_fix else _fold
    folded_question = fold(question)
    if "toplam kdv" in folded_question:
        labels = ("toplam kdv",)
    else:
        labels = next((found for triggers, found in QUESTION_LABELS
                       if any(fold(term) in folded_question for term in triggers)), ())
    empty = {"amount": None, "span": None, "repair": None}
    if not labels:
        return {"status": "unsupported_question", **empty}
    lines = [line.strip() for line in str(text or "").splitlines() if line.strip()]
    for index, line in enumerate(lines):
        if not any(fold(label) in fold(line) for label in labels):
            continue
        for span in (line, lines[index + 1] if index + 1 < len(lines) else ""):
            matches = list(_AMOUNT.finditer(span))
            if not matches:
                continue
            values = {numeric_value(match.group()) for match in matches} - {None}
            if len(values) != 1:
                return {"status": "ambiguous_evidence", **empty}
            match = next(m for m in matches if numeric_value(m.group()) is not None)
            if not sign_check:
                return {"status": "found", "amount": str(values.pop()), "span": span,
                        "repair": None}
            return {**read_amount(span[:match.start()], match.group(), span[match.end():]),
                    "span": span}
        return {"status": "no_evidence", **empty}
    return {"status": "no_evidence", **empty}


def verify_multilayout_v3(question: str, prediction: str, ocr_by_psm: dict[int, str],
                          tolerance: Decimal = Decimal("0.01"), label_fix: bool = True,
                          sign_check: bool = True) -> dict:
    """Require PSM 11 and at least one other layout to agree without conflicts.

    With label_fix=False and sign_check=False the decisions equal version 2.
    """
    sources = {int(psm): labeled_amount(question, text, label_fix, sign_check)
               for psm, text in ocr_by_psm.items()}
    found = {psm: Decimal(source["amount"]) for psm, source in sources.items()
             if source["status"] == "found"}
    amounts = set(found.values())
    parsed = numeric_value(prediction)
    if parsed is None:
        decision, reason = "insufficient_evidence", "unparseable_answer"
    elif len(amounts) > 1:
        decision, reason = "insufficient_evidence", "ocr_disagreement"
    elif 11 not in found or len(found) < 2:
        decision, reason = "insufficient_evidence", "uncorroborated_ocr"
    elif abs(parsed - next(iter(amounts))) <= tolerance:
        decision, reason = "supported", "amount_matches"
    else:
        decision, reason = "contradicted", "amount_conflict"
    return {"decision": decision, "reason": reason,
            "evidence_amount": str(next(iter(amounts))) if len(amounts) == 1 else None,
            "sources": sources}
