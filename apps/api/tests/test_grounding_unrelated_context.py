import unittest
from app.detectors.grounding import evaluate_grounding

class GroundingContextTests(unittest.TestCase):
    def test_unrelated_documents_do_not_increase_coverage(self):
        output = "Elephants migrate during summer"
        missing = evaluate_grounding(output, [])
        unrelated = evaluate_grounding(output, ["Database query performance"])
        exact = evaluate_grounding(output, [output])
        self.assertEqual(unrelated.metadata["grounding_score"], missing.metadata["grounding_score"])
        self.assertEqual(unrelated.evidence[0].support, "unsupported")
        self.assertEqual(exact.metadata["grounding_score"], 1.0)
        self.assertFalse(exact.detected)
