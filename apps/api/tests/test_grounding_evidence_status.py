import unittest
from app.detectors.grounding import evaluate_grounding

class GroundingEvidenceStatusTests(unittest.TestCase):
    def test_fully_matching_text_does_not_claim_factual_verification_or_unsupported_claim(self):
        result = evaluate_grounding("Verified account balance", ["Verified account balance"])
        self.assertFalse(result.detected)
        self.assertEqual(result.evidence[0].support, "lexical_match")
        self.assertIn("not factual verification", result.evidence[0].detail)
    def test_short_terms_are_unassessable_not_proven_false(self):
        result = evaluate_grounding("Yes", ["Yes"])
        self.assertFalse(result.detected)
        self.assertEqual(result.score, 0.0)
        self.assertEqual(result.metadata["unsupported_claims"], 0)
        self.assertEqual(result.evidence[0].support, "unassessable")
        self.assertIn("cannot establish support", result.evidence[0].detail)
    def test_partial_and_unsupported_are_distinct(self):
        self.assertEqual(evaluate_grounding("Elephants migrate", ["Elephants"]).evidence[0].support, "partial")
        self.assertEqual(evaluate_grounding("Elephants migrate", ["Database"]).evidence[0].support, "unsupported")
