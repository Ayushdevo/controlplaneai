import unittest

from app.risk.engine import calculate_risk


class WeightOverflowTest(unittest.TestCase):
    def policy(self, weights):
        return {"thresholds": {"modify": 30, "review": 60, "block": 80},
                "weights": weights, "rules": {}}

    def test_unrepresentable_integer_rejected_as_invalid_policy(self):
        with self.assertRaisesRegex(ValueError, "weights"):
            calculate_risk([], self.policy({"privacy": 10**400}))

    def test_overflowing_sum_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "weights"):
            calculate_risk([], self.policy({"privacy": 1e308, "bias": 1e308}))

    def test_valid_weights_still_yield_allow(self):
        risk, _, decision, _ = calculate_risk([], self.policy({"privacy": 2, "bias": 1}))
        self.assertEqual(risk, 0)
        self.assertEqual(decision.value, "ALLOW")
