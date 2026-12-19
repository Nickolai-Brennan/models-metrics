import json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from normalize_wtr import wtr
from test_free_pilot import CacheTests

class WeatherTests(unittest.TestCase):
    def test_fixture(self):
        fixture=json.loads((ROOT/'examples/fixture.json').read_text())
        actual=wtr(fixture['input'])
        for key, expected in fixture['expected'].items():
            if isinstance(expected,(int,float)):
                self.assertAlmostEqual(actual[key],expected)
            else:
                self.assertEqual(actual[key],expected)
    def test_missing(self):
        self.assertIsNone(wtr({})['adjusted'])
        self.assertIsNone(wtr({})['observed'])
