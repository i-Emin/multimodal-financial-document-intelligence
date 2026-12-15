import unittest
from decimal import Decimal
from src.metrics import normalize_answer, exact_match, numeric_value, value_match

class MetricsTest(unittest.TestCase):
    def test_normalized_text(self):
        self.assertEqual(normalize_answer("  FATURA   TOPLAMI "), "fatura toplami")
        self.assertEqual(exact_match("İstanbul", "İSTANBUL"), 1)
    def test_turkish_amount(self):
        self.assertEqual(numeric_value("₺1.091.897,32"), Decimal("1091897.32"))
        self.assertEqual(numeric_value("21.600,00 TL"), Decimal("21600.0"))
        self.assertEqual(value_match("₺1.200,00", "1200"), 1)
    def test_sentence_and_ocr_errors(self):
        self.assertEqual(value_match("₺2.333,24", "Toplam KDV tutarı 2.333,24 TL'dir."), 1)
        self.assertEqual(value_match("₺75.195,01", "575.195,01 TL"), 0)
        self.assertIsNone(numeric_value("100 TL ve 200 TL"))
    def test_different_amount(self):
        self.assertEqual(value_match("2.000,00 TL", "2000,50"), 0)
    def test_missing(self):
        self.assertIsNone(numeric_value("belirtilmemiş"))
        self.assertEqual(exact_match("12", ""), 0)

if __name__ == "__main__": unittest.main()
