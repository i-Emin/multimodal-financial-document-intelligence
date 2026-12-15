import unittest
from src.verification import extract_evidence, verify_answer

class VerificationTest(unittest.TestCase):
    def test_supported_sentence(self):
        text = "Toplam KDV 2.333,24 TL\nÖdenecek Tutar 13.999,40 TL"
        result = verify_answer("Toplam KDV tutarı kaçtır?", "Toplam KDV tutarı 2.333,24 TL'dir.", text)
        self.assertEqual(result["decision"], "supported")
        self.assertEqual(result["evidence_amount"], "2333.24")

    def test_conflict(self):
        result = verify_answer("Cezai şart tutarı kaç TL'dir?", "575.195,01 TL",
                               "Cezai Şart Tutarı 75.195,01 TL")
        self.assertEqual(result["decision"], "contradicted")

    def test_missing_and_ambiguous(self):
        self.assertEqual(verify_answer("Ara toplam kaç TL'dir?", "100,00", "")["decision"],
                         "insufficient_evidence")
        self.assertEqual(extract_evidence("Ara toplam kaç TL'dir?",
                         "Ara Toplam 100,00 TL\nAra Toplam 200,00 TL")["status"],
                         "ambiguous_evidence")

    def test_question_not_dataset_field(self):
        result = verify_answer("Ödenecek tutar kaçtır?", "13.999,40 TL",
                               "Toplam KDV 2.333,24\nÖdenecek Tutar\n13.999,40 TL")
        self.assertEqual(result["decision"], "supported")
