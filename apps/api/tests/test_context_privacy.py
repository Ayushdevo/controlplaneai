import unittest
from app.schemas.evaluation import EvaluationRequest
from app.services.evaluation import EvaluationService

class ContextPrivacyTests(unittest.TestCase):
    def test_context_sensitive_email_is_flagged_but_not_serialized(self):
        secret = "private-test@example.org"
        result = EvaluationService().evaluate(EvaluationRequest(input="Summarize", output="Record available", context=["Contact " + secret]))
        matched = [d for d in result.detectors if d.category == "privacy" and d.detected]
        self.assertEqual([d.metadata["source"] for d in matched], ["context"])
        self.assertNotIn(secret, result.model_dump_json())
        self.assertEqual(result.detectors_run.count("privacy"), 1)
        self.assertIsNone(result.redacted_output)
        self.assertGreaterEqual(result.risk_score, 45)
