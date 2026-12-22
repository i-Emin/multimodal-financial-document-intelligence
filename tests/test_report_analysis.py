"""The numbers quoted in the report must match the committed analysis file."""
import json
import unittest
from pathlib import Path

from src.metrics import numeric_value
from src.verification import _fold

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = json.loads((ROOT / "results/report_analysis/analysis.json").read_text("utf-8"))


class ReportNumbers(unittest.TestCase):
    def test_primary_accuracy_and_pairs(self):
        accuracy = ANALYSIS["accuracy"]
        self.assertEqual((accuracy["image"]["correct"], accuracy["ocr"]["correct"]), (58, 35))
        pairs = accuracy["paired"]
        self.assertEqual([pairs[k] for k in ("both_correct", "image_only", "ocr_only", "both_wrong")],
                         [35, 23, 0, 2])

    def test_policy_table(self):
        expected = {  # approved, wrong approvals, false contradictions
            ("ocr", "Always accept"): (60, 25, 0), ("ocr", "Format gate only"): (56, 21, 0),
            ("ocr", "Single-layout rule"): (28, 9, 0), ("ocr", "Multi-layout rule"): (27, 4, 1),
            ("ocr", "Prediction consensus"): (35, 0, 0), ("image", "Always accept"): (60, 2, 0),
            ("image", "Format gate only"): (58, 0, 0), ("image", "Single-layout rule"): (19, 0, 9),
            ("image", "Multi-layout rule"): (27, 0, 5), ("image", "Prediction consensus"): (35, 0, 0)}
        for (arm, policy), values in expected.items():
            row = ANALYSIS["policies_test"][arm][policy]
            self.assertEqual((row["approved"], row["approved_wrong"], row["contradicted_correct"]),
                             values, (arm, policy))

    def test_failure_analysis(self):
        extra = ANALYSIS["post_hoc"]
        wrong = extra["verifier_wrong_decisions"]
        self.assertEqual((wrong["wrong_decisions"], wrong["caused_by_spurious_leading_digit"]), (10, 10))
        self.assertEqual(extra["lira_sign"]["wrong_amounts_with_digit_reading"], 37)
        self.assertEqual(extra["layout_error_correlation_test"]["all_three_wrong"], 6)
        self.assertEqual(extra["discount_label_defect"]["discount_questions_with_evidence"], 0)

    def test_known_defect_in_the_frozen_label_matching(self):
        """Documents report section 7.3; the frozen rule is deliberately left unchanged."""
        self.assertNotIn("toplam iskonto", _fold("Toplam İskonto"))

    def test_blurred_answers_would_pass_the_format_gate(self):
        blurred = [p for p in ANALYSIS["image_probes"]
                   if p["condition"] == "blur_radius_3" and not p["amount_correct"]]
        self.assertEqual(len(blurred), 4)
        for probe in blurred:
            self.assertIsNotNone(numeric_value(probe["prediction"]))
            self.assertTrue(probe["prediction"].startswith("6"))


if __name__ == "__main__":
    unittest.main()
