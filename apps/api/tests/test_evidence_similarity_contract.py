import unittest
from pydantic import ValidationError
from app.schemas.evaluation import Evidence


class EvidenceSimilarityContractTest(unittest.TestCase):
    def test_nonfinite_or_out_of_range_similarity_is_rejected(self):
        for value in (-.01,1.01,float('nan'),float('inf')):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                Evidence(label='source',detail='match',similarity=value)

    def test_optional_and_boundary_values_are_valid(self):
        for value in (None,0.,.5,1.):
            self.assertEqual(Evidence(label='source',detail='match',similarity=value).similarity,value)
