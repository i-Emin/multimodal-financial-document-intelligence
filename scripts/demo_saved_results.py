"""Replay a successful answer and a failure from the frozen test artifacts.

This is a saved-results demonstration; no GPU, model download or network is needed.
Run: python scripts/demo_saved_results.py
"""
import csv
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "final_test"


def read_rows(name):
    with (RESULTS / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def show(row):
    print("Document:", row["document_id"], "| Type:", row["document_type"])
    print("Question:", row["question"])
    print("Reference:", row["reference"])
    print("Model answer:", row["prediction"])
    print("Correct under frozen metric:", bool(int(row["correct"])))
    print("Verifier:", row["decision"], "| Reason:", row["reason"])
    print("OCR evidence amount:", row["evidence_amount"] or "unavailable")
    print()


def main():
    rows = read_rows("verification_v2_predictions.csv")
    success = next(row for row in rows if row["mode"] == "image"
                   and row["document_type"] == "invoice"
                   and row["correct"] == "1" and row["decision"] == "supported")
    failure = next(row for row in rows if row["document_id"] == "contract_000093"
                   and row["field"] == "contract_amount" and row["mode"] == "ocr")
    correct_image = next(row for row in rows if row["document_id"] == "contract_000093"
                         and row["field"] == "contract_amount" and row["mode"] == "image")
    print("=== Typical supported answer ===")
    show(success)
    print("=== Correlated OCR failure: wrong answer supported ===")
    show(failure)
    print("=== Same document: correct image answer contradicted ===")
    show(correct_image)
    degraded = read_rows("degraded_image_predictions.csv")
    blank = next(row for row in degraded if row["condition"] == "blank_page")
    print("=== Missing visual input ===")
    print("Document:", blank["document_id"], "| Reference:", blank["reference"])
    print("Blank-page answer:", blank["prediction"])
    print("\nReplay only. For live inference, use notebooks/06_frozen_final_test.ipynb.")


if __name__ == "__main__":
    main()
