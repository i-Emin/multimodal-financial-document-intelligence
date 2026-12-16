import unittest
from src.consensus import verify_consensus

class ConsensusTest(unittest.TestCase):
    def test_same_amount_different_text(self):
        self.assertEqual(verify_consensus("Toplam 2.333,24 TL'dir.", "₺2.333,24")["decision"], "supported")
    def test_disagreement(self):
        self.assertEqual(verify_consensus("575.195,01 TL", "75.195,01 TL")["decision"], "insufficient_evidence")
    def test_unparseable(self):
        self.assertEqual(verify_consensus("Bulunamadı", "75.195,01 TL")["reason"], "unparseable_prediction")
