"""Evaluation utilities for the YZM5110 academic pilot.

No dataset-specific results are included here.
"""
import re
import unicodedata

def normalize_answer(text):
    """Case and whitespace normalization for exact-match comparison."""
    s = unicodedata.normalize("NFKC", str(text or "")).strip().casefold()
    s = re.sub(r"\s+", " ", s)
    return s

def exact_match(reference, prediction):
    return int(normalize_answer(reference) == normalize_answer(prediction))

def numeric_value(text):
    """Parse one Turkish-formatted amount; reject missing or multiple numbers."""
    from decimal import Decimal, InvalidOperation
    s = unicodedata.normalize("NFKC", str(text or ""))
    tokens = re.findall(r"(?<!\d)[+-]?\d[\d.,]*", s)
    if len(tokens) != 1:
        return None
    token = tokens[0].rstrip(".,")
    if "," in token:
        whole, decimal = token.rsplit(",", 1)
        if not decimal.isdigit() or len(decimal) > 2:
            return None
        token = whole.replace(".", "") + "." + decimal
    elif "." in token:
        parts = token.split(".")
        if len(parts) > 1 and all(len(part) == 3 for part in parts[1:]):
            token = "".join(parts)
        else:
            return None
    try:
        return Decimal(token)
    except InvalidOperation:
        return None

def value_match(reference, prediction, abs_tol=0.01):
    """Numeric comparison where both sides are parseable, else exact match."""
    r, p = numeric_value(reference), numeric_value(prediction)
    if r is not None and p is not None:
        from decimal import Decimal
        return int(abs(r - p) <= Decimal(str(abs_tol)))
    return exact_match(reference, prediction)
