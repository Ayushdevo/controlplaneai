import unittest
from app.schemas.evaluation import EvaluationRequest
from app.schemas.review import ReviewRequest
from app.services.demo_store import DemoStore
from app.services.evaluation import EvaluationService

class ReviewPrivacyTests(unittest.TestCase):
    def test_review_comment_pii_is_not_retained_in_audit_records(self):
        store = DemoStore()
        evaluation = store.save_evaluation(EvaluationService().evaluate(EvaluationRequest(input="hello", output="hello")))
        secret = "confidential@example.org"
        review = ReviewRequest(audit_id=evaluation.audit_id, reviewer="Test Reviewer", decision="APPROVE", comment="Checked " + secret)
        record = store.add_review(review)
        self.assertEqual(record.comment, "Checked [EMAIL_REDACTED]")
        self.assertNotIn(secret, store.get_evaluation(evaluation.audit_id).model_dump_json())
        self.assertNotIn(secret, store.reviews[0].model_dump_json())
        self.assertIn(secret, review.comment)

    def test_expanding_redactions_stay_within_review_comment_schema(self):
        store = DemoStore()
        evaluation = store.save_evaluation(EvaluationService().evaluate(EvaluationRequest(input="hello")))
        text = "a@b.co " * 280
        record = store.add_review(ReviewRequest(audit_id=evaluation.audit_id, reviewer="Test Reviewer", decision="BLOCK", comment=text))
        self.assertLessEqual(len(record.comment), 2000)
        self.assertNotIn("a@b.co", record.comment)
        self.assertTrue(record.comment.endswith(" [truncated]"))
