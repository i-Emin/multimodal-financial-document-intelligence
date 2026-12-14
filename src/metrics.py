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
    """Parse a Turkish-formatted monetary number; return None if ambiguous."""
    s = str(text or "").strip()
    s = re.sub(r"(?:₺|\bTL\b|\bTRY\b|\s)", "", s, flags=re.I)
    s = re.sub(r"[^0-9,.-]", "", s)
    if not s or not re.search(r"\d", s): return None
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    elif s.count(".") > 1:
        s = s.replace(".", "")
    try: return float(s)
    except ValueError: return None

def value_match(reference, prediction, abs_tol=0.01):
    """Numeric comparison where both sides are parseable, else exact match."""
    r, p = numeric_value(reference), numeric_value(prediction)
    if r is not None and p is not None:
        return int(abs(r - p) <= abs_tol)
    return exact_match(reference, prediction)
