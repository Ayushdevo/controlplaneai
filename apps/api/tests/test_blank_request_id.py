import unittest
from pydantic import ValidationError
from app.schemas.evaluation import EvaluationRequest


class BlankRequestIdTest(unittest.TestCase):
    def test_optional_request_id_cannot_be_empty_or_whitespace(self):
        for request_id in ('', ' ', '\t'):
            with self.subTest(request_id=request_id), self.assertRaises(ValidationError):
                EvaluationRequest(input='hello', request_id=request_id)

    def test_absent_and_valid_id_are_preserved(self):
        self.assertIsNone(EvaluationRequest(input='hello').request_id)
        self.assertEqual(EvaluationRequest(input='hello',request_id='trace-123').request_id, 'trace-123')
