import unittest
from app.schemas.evaluation import EvaluationRequest
from app.services.evaluation import EvaluationService


class EmptyOutputCoverageTest(unittest.TestCase):
    def test_missing_output_does_not_claim_full_evidence_coverage(self):
        result=EvaluationService().evaluate(EvaluationRequest(input='hello',output='  ',context=['source']))
        self.assertEqual(result.evidence_coverage,0)
        grounding=next(d for d in result.detectors if d.category=='hallucination')
        self.assertFalse(grounding.detected)

    def test_supported_output_uses_grounding_metadata(self):
        result=EvaluationService().evaluate(EvaluationRequest(input='explain',output='Verified account balance',
                                                               context=['Verified account balance']))
        self.assertEqual(result.evidence_coverage,100)
