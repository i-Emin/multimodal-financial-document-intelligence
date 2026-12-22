import csv
import json
import unittest
from pathlib import Path

from src.followup import (POLICIES, mismatched_pages, policy_counts, policy_decisions,
                          select_questions, used_document_ids)
from src.verification import _fold, _labels_for_question
from src.verification_v2 import verify_multilayout
from src.verification_v3 import labeled_amount, read_amount, verify_multilayout_v3

ROOT = Path(__file__).resolve().parents[1]
DISCOUNT = "Toplam iskonto kaç TL’dir?"
CONTRACT = "Sözleşme bedeli kaç TL’dir?"


def saved_views(row):
    """Rebuild minimal OCR text from the evidence lines saved by the earlier runs."""
    question = row["question"]
    labels = ("toplam kdv",) if "toplam kdv" in _fold(question) else _labels_for_question(question)
    views = {}
    for psm, source in json.loads(row["sources_json"]).items():
        span = source["span"] or ""
        has_label = any(_fold(label) in _fold(span) for label in labels)
        views[int(psm)] = span if has_label or not span else f"{labels[0]}\n{span}"
    return views


def test_rows():
    path = ROOT / "results/final_test/verification_v2_predictions.csv"
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class LabelFixTest(unittest.TestCase):
    def test_dotted_capital_label_is_found(self):
        text = "Ara Toplam v10.000,00\nToplam İskonto v1.250,50\nGenel Toplam v8.749,50"
        self.assertEqual(labeled_amount(DISCOUNT, text)["amount"], "1250.50")
        self.assertEqual(labeled_amount(DISCOUNT, text, label_fix=False)["status"], "no_evidence")


class SignCheckTest(unittest.TestCase):
    def test_visible_mark_is_accepted(self):
        for line in ("Sözleşme Bedeli ₺889.097,49", "Sözleşme Bedeli t889.097,49",
                     "Sözleşme Bedeli »889.097,49", "Sözleşme Bedeli 889.097,49 TL"):
            self.assertEqual(labeled_amount(CONTRACT, line)["amount"], "889097.49", line)

    def test_unmarked_amount_is_not_evidence(self):
        for line in ("Sözleşme Bedeli 512.355,89", "Sözleşme Bedeli: 512.355,89",
                     "Sözleşme Bedeli512.355,89"):
            self.assertEqual(labeled_amount(CONTRACT, line)["status"],
                             "unresolved_currency_sign", line)

    def test_impossible_grouping_reveals_the_sign(self):
        result = labeled_amount(CONTRACT, "Sözleşme Bedeli 5889.097,49")
        self.assertEqual((result["amount"], result["repair"]), ("889097.49", "sign_digit_removed"))

    def test_malformed_amount_is_refused(self):
        self.assertEqual(read_amount("Ara Toplam v", "242.7196,52", "")["status"],
                         "malformed_amount")


class ReplayTest(unittest.TestCase):
    """The rule was written with these rows in view, so this is a regression check only."""

    def test_switches_off_equals_version_2(self):
        for row in test_rows():
            views = saved_views(row)
            old = verify_multilayout(row["question"], row["prediction"], views)["decision"]
            new = verify_multilayout_v3(row["question"], row["prediction"], views,
                                        label_fix=False, sign_check=False)["decision"]
            self.assertEqual((old, new), (row["decision"], row["decision"]))

    def test_saved_test_lines(self):
        def counts(mode):
            return policy_counts(
                {"correct": int(row["correct"]),
                 "decision": verify_multilayout_v3(row["question"], row["prediction"],
                                                   saved_views(row))["decision"]}
                for row in test_rows() if row["mode"] == mode)
        ocr, image = counts("ocr"), counts("image")
        self.assertEqual((ocr["approved_correct"], ocr["approved_wrong"],
                          ocr["contradicted_correct"]), (21, 0, 0))
        self.assertEqual((image["approved_correct"], image["approved_wrong"],
                          image["contradicted_correct"]), (26, 0, 0))


class DesignTest(unittest.TestCase):
    def setUp(self):
        fields = {"invoice": ("vat_total", "payable_amount"), "offer": ("subtotal", "total_discount"),
                  "contract": ("contract_amount", "penalty_amount")}
        self.rows = [dict(document_id=f"{kind}_{number:06d}", document_type=kind, field=field,
                          question="?", answer=f"₺{number}.{position}00,00",
                          image_path=f"images/{kind}/{number}.png")
                     for kind, names in fields.items() for number in range(1, 9)
                     for position, field in enumerate(("supplier_name",) + names)]

    def test_selection_skips_earlier_documents(self):
        chosen = select_questions(self.rows, offset=3, docs_per_type=4)
        self.assertEqual(len(chosen), 24)
        self.assertEqual(min(row["document_id"] for row in chosen), "contract_000004")
        self.assertNotIn("supplier_name", {row["field"] for row in chosen})
        with self.assertRaises(RuntimeError):
            select_questions(self.rows, offset=6, docs_per_type=4)

    def test_mismatched_page_has_same_type_and_another_answer(self):
        chosen = select_questions(self.rows, offset=0, docs_per_type=5)
        pairs = mismatched_pages(chosen)
        self.assertEqual(len(pairs), len(chosen))
        for (document, field), shown in pairs.items():
            self.assertNotEqual(document, shown["document_id"])
            self.assertEqual(field, shown["field"])
            self.assertEqual(document.split("_")[0], shown["document_type"])

    def test_committed_results_list_used_documents(self):
        used = used_document_ids(ROOT / "results")
        self.assertIn("contract_000063", used)
        self.assertIn("offer_000151", used)

    def test_every_policy_decides(self):
        views = {3: "Sözleşme Bedeli 512.355,89", 6: "Sözleşme Bedeli 512.355,89",
                 11: "Sözleşme Bedeli\nv12.355,89"}
        result = policy_decisions(CONTRACT, "12.355,89 TL", "512.355,89", "12.355,89 TL", views)
        self.assertEqual(tuple(result), POLICIES)
        self.assertEqual(result["single_layout"]["decision"], "contradicted")
        self.assertEqual(result["multi_layout_v3"]["decision"], "insufficient_evidence")


class NotebookTest(unittest.TestCase):
    def test_notebook_carries_the_same_code(self):
        path = ROOT / "notebooks/10_followup_validation.ipynb"
        cells = ["".join(cell["source"])
                 for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]]
        for name in ("verification_v3", "followup"):
            source = (ROOT / f"src/{name}.py").read_text(encoding="utf-8").strip()
            header = f"%%writefile /content/mfdi/src/{name}.py\n"
            embedded = [cell[len(header):].strip() for cell in cells if cell.startswith(header)]
            self.assertEqual(embedded, [source], name)


if __name__ == "__main__":
    unittest.main()
