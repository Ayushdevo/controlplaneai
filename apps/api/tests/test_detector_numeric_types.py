import unittest
from pydantic import ValidationError
from app.schemas.evaluation import Evidence, DetectorResult

class DetectorNumericTests(unittest.TestCase):
    def test_boolean_or_string_signals_are_rejected(self):
        for bad in (True, False, "0.5"):
            with self.assertRaises(ValidationError):
                Evidence(label="signal", detail="detail", similarity=bad)
            with self.assertRaises(ValidationError):
                DetectorResult(category="test", score=bad, confidence=0.5, severity="low", detected=False)
        self.assertEqual(Evidence(label="signal", detail="detail", similarity=0).similarity, 0)
