import unittest
from src.verification_v2 import verify_multilayout

class MultiLayoutTest(unittest.TestCase):
    def test_agreement(self):
        texts={3:"Toplam KDV »2.333,24",6:"Toplam KDV »2.333,24",
               11:"Toplam KDV\n\n»2.333,24"}
        self.assertEqual(verify_multilayout("Toplam KDV tutarı kaçtır?","2.333,24 TL",texts)["decision"],"supported")
    def test_conflict_abstains(self):
        texts={3:"Cezai Şart Tutarı 512.728,75",6:"Cezai Şart Tutarı 512.728,75",
               11:"Cezai Şart Tutarı\n\n»12.728,75"}
        result=verify_multilayout("Cezai şart tutarı kaç TL'dir?","12.728,75 TL",texts)
        self.assertEqual((result["decision"],result["reason"]),("insufficient_evidence","ocr_disagreement"))
    def test_no_independent_layout(self):
        texts={3:"Ara Toplam 100,00",6:"Ara Toplam 100,00",11:"no OCR"}
        self.assertEqual(verify_multilayout("Ara toplam kaç TL'dir?","100,00",texts)["decision"],
                         "insufficient_evidence")
