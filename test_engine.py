import unittest
from engine import analyze, hand_value, parse_card, remaining_deck

def payload():
    return {"players": [["10C","6P"], ["7D"]], "dealer": "9T", "simulations": 1000}

class EngineTests(unittest.TestCase):
    def test_aces(self):
        self.assertEqual(hand_value([parse_card("AC"),parse_card("AP"),parse_card("9T")]), (21,True))
        self.assertEqual(hand_value([parse_card("AC"),parse_card("KP"),parse_card("9T")]), (20,False))
    def test_deck(self):
        self.assertEqual(len(remaining_deck([parse_card("AC")])),51)
    def test_duplicate(self):
        p=payload();p["dealer"]="10C"
        with self.assertRaises(ValueError): analyze(p)
    def test_probabilities(self):
        p=payload();a=analyze(p)
        self.assertEqual(a["remaining"],48)
        self.assertAlmostEqual(sum(r["probability"] for r in a["ranks"]),100)
        self.assertAlmostEqual(a["risk"], sum(r["probability"] for r in a["ranks"] if r["bust"]))
        for r in a["outcomes"].values(): self.assertAlmostEqual(sum(r.values()),100)
        self.assertEqual(a,analyze(p))
    def test_natural(self):
        p=payload();p["players"][0]=["AC","KP"]
        self.assertNotIn("HIT",analyze(p)["outcomes"])
    def test_invalid(self):
        p=payload();p["players"][0]=["XX","6P"]
        with self.assertRaises(ValueError): analyze(p)
if __name__ == "__main__": unittest.main()
