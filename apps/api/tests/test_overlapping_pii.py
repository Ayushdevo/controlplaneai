import unittest

from app.detectors.pii import detect_pii


class OverlappingPIITest(unittest.TestCase):
    def test_entire_overlapping_entity_is_redacted(self):
        result, redacted = detect_pii("Synthetic +1 (234) 5678 9012 3456 7890 end")
        self.assertTrue(result.detected)
        self.assertEqual(redacted, "Synthetic [CREDIT_CARD_REDACTED] end")
        self.assertEqual(len(result.metadata["entities"]), 1)

    def test_disjoint_entities_keep_individual_redactions(self):
        result, redacted = detect_pii("Contact demo@example.invalid or +1 234 567 8901.")
        self.assertEqual(redacted, "Contact [EMAIL_REDACTED] or [PHONE_REDACTED].")
        self.assertEqual(len(result.metadata["entities"]), 2)
