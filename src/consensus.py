"""Simple prediction-consensus abstention control.

The control compares two model answers and never reads the reference answer.
"""
from decimal import Decimal
from .metrics import numeric_value


def verify_consensus(ocr_prediction: str, image_prediction: str,
                     tolerance: Decimal = Decimal("0.01")) -> dict:
    ocr_amount = numeric_value(ocr_prediction)
    image_amount = numeric_value(image_prediction)
    if ocr_amount is None or image_amount is None:
        return {"decision": "insufficient_evidence", "reason": "unparseable_prediction"}
    if abs(ocr_amount - image_amount) <= tolerance:
        return {"decision": "supported", "reason": "predictions_agree"}
    return {"decision": "insufficient_evidence", "reason": "predictions_disagree"}
