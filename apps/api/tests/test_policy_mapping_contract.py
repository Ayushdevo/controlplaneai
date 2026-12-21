import unittest
from app.risk.engine import calculate_risk

class PolicyMappingTests(unittest.TestCase):
    def test_missing_or_invalid_policy_sections_fail_cleanly(self):
        good = {"thresholds": {"modify": 20, "review": 50, "block": 80},
                "weights": {"privacy": 1}, "rules": {}}
        for bad in (None, {}, {**good, "weights": []}, {**good, "rules": "none"},
                    {**good, "thresholds": None}, {**good, "weights": {" ": 1}}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                calculate_risk([], bad)
        self.assertEqual(calculate_risk([], good)[0], 0)
