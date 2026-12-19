import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("calculation", ROOT / "implementation/model.py")
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)

class TestExample(unittest.TestCase):
    def test_fixture(self):
        fixture = json.loads((ROOT / "examples/fixture.json").read_text())
        self.assertAlmostEqual(model.calculate(fixture["input"]), fixture["expected"], places=8)

if __name__ == "__main__":
    unittest.main()

