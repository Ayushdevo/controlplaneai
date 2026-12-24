import unittest
from app.detectors.pii import detect_pii
from app.schemas.evaluation import Decision
from app.services.recommendation import recommended_action

class ModificationRecommendationTests(unittest.TestCase):
    def test_output_privacy_gets_specific_redaction_guidance(self):
        pii,_=detect_pii("Email: visitor@example.org")
        pii.metadata["source"]="output"
        self.assertTrue(pii.detected)
        self.assertIn("Redact sensitive output",recommended_action(Decision.MODIFY,[pii]))
    def test_input_privacy_and_nonprivacy_flags_do_not_suggest_output_redaction(self):
        pii,_=detect_pii("Email: visitor@example.org")
        pii.metadata["source"]="context"
        for detectors in ([pii],[]):
            self.assertIn("Revise",recommended_action(Decision.MODIFY,detectors))
        self.assertIn("Block",recommended_action(Decision.BLOCK,[pii]))
