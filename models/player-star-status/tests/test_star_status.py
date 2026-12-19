"""Independent fixtures and boundary checks for the proposed formula."""
import json
import pathlib
import sys
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "implementation"))
from star_status import calculate, percentile, tier

class StarTests(unittest.TestCase):
    def test_example(self):
        data = json.loads((ROOT / "examples/synthetic.json").read_text())
        result = calculate(data)
        self.assertAlmostEqual(result["score"], 76.5)
        self.assertEqual(result["tier"], "Major star")
    def test_missing(self):
        self.assertIsNone(calculate({})["score"])
        result = calculate({"recognition": {"survey": 80}, "social": {"followers": 70, "engagement": 70}, "live": {"gallery": 90, "share": 90}})
        self.assertAlmostEqual(result["score"], (24 + 21 + 22.5) / .85)
        self.assertEqual(result["status"], "partial_provisional")
    def test_percentile(self):
        self.assertAlmostEqual(percentile(0, [0]*15 + [1]*15), 25)
        with self.assertRaises(ValueError):
            percentile(1, [1]*29)
    def test_boundaries(self):
        for n, label in [(0,"Limited measured visibility"),(40,"Emerging visibility"),(60,"Recognized player"),(75,"Major star"),(90,"Global star"),(100,"Global star")]:
            self.assertEqual(tier(n), label)
    def test_invalid(self):
        for value in [float("nan"), float("inf"), -1, 101, True]:
            with self.assertRaises(ValueError):
                calculate({"social": {"followers": value}})
    def test_bounds(self):
        for n in [0, 100]:
            from star_status import METRICS
            result = calculate({k: {m:n for m in v} for k,v in METRICS.items()})
            self.assertAlmostEqual(result["score"], n)
    def test_monotonic(self):
        low = calculate({"recognition":{"survey":50},"social":{"followers":50,"engagement":50},"live":{"gallery":50,"share":50}})
        high = calculate({"recognition":{"survey":60},"social":{"followers":50,"engagement":50},"live":{"gallery":50,"share":50}})
        self.assertGreater(high["score"], low["score"])

if __name__ == "__main__":
    unittest.main()
