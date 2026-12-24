from collections import Counter
from datetime import datetime, timezone
from threading import RLock
from uuid import UUID

from app.detectors.pii import detect_pii
from app.schemas.evaluation import Decision, EvaluationResponse
from app.schemas.review import ReviewRecord, ReviewRequest


class DemoStore:
    def __init__(self) -> None:
        self.evaluations: dict[UUID, EvaluationResponse] = {}
        self.reviews: list[ReviewRecord] = []
        self._lock = RLock()

    def save_evaluation(self, evaluation: EvaluationResponse) -> EvaluationResponse:
        with self._lock:
            self.evaluations[evaluation.audit_id] = evaluation.model_copy(deep=True)
        return evaluation.model_copy(deep=True)

    def list_evaluations(self) -> list[EvaluationResponse]:
        with self._lock:
            return [item.model_copy(deep=True) for item in self.evaluations.values()]

    def list_incidents(self) -> list[EvaluationResponse]:
        return [item for item in self.list_evaluations() if item.decision != Decision.ALLOW]

    def get_evaluation(self, audit_id: UUID) -> EvaluationResponse | None:
        with self._lock:
            evaluation = self.evaluations.get(audit_id)
            return evaluation.model_copy(deep=True) if evaluation is not None else None

    def add_review(self, request: ReviewRequest, previous_decision: str | None = None) -> ReviewRecord:
        with self._lock:
            evaluation = self.evaluations.get(request.audit_id)
            if evaluation is None:
                raise ValueError("Cannot review an unknown evaluation")
            previous_decision = evaluation.decision.value
            _, safe_comment = detect_pii(request.comment)
            if len(safe_comment) > 2000:
                safe_comment = safe_comment[:1988] + " [truncated]"
            record = ReviewRecord(
                **{**request.model_dump(), "comment": safe_comment},
                timestamp=datetime.now(timezone.utc),
                previous_decision=previous_decision,
            )
            self.reviews.append(record)
            final = {"APPROVE": "ALLOW", "BLOCK": "BLOCK", "MODIFY": "MODIFY", "FALSE_POSITIVE": "ALLOW", "NEEDS_INVESTIGATION": "HUMAN_REVIEW"}[request.decision.value]
            evaluation.decision = Decision(final)
            evaluation.recommended_action = {
                Decision.ALLOW: "Allow response",
                Decision.MODIFY: "Redact sensitive values before release",
                Decision.HUMAN_REVIEW: "Route to a qualified reviewer before release",
                Decision.BLOCK: "Block delivery and investigate the signal",
            }[evaluation.decision]
            evaluation.human_override = {"reviewer": request.reviewer, "decision": request.decision.value, "comment": safe_comment, "timestamp": record.timestamp.isoformat(), "previous_decision": previous_decision}
            return record.model_copy(deep=True)

    def conversation_risk(self, conversation_id: str | None, application: str | None = None) -> float:
        if not conversation_id:
            return 0.0
        with self._lock:
            return max(
                (item.risk_score / 100 for item in self.evaluations.values()
                 if item.conversation_id == conversation_id
                 and (application is None or item.application == application)),
                default=0.0,
            )

    def analytics(self) -> dict:
        with self._lock:
            evaluations = self.list_evaluations()
            review_count = len(self.reviews)
        category_counts = Counter(
            category
            for evaluation in evaluations
            for category in {detector.category for detector in evaluation.detectors if detector.detected}
        )
        return {
            "evaluations": len(evaluations),
            "flagged": sum(item.decision != "ALLOW" for item in evaluations),
            "blocked": sum(item.decision == "BLOCK" for item in evaluations),
            "reviews": sum(item.decision == "HUMAN_REVIEW" for item in evaluations),
            "human_overrides": review_count,
            "allowed": sum(item.decision == "ALLOW" for item in evaluations),
            "average_risk_score": round(sum(item.risk_score for item in evaluations) / len(evaluations)) if evaluations else 0,
            "average_latency_ms": round(sum(item.latency_ms for item in evaluations) / len(evaluations)) if evaluations else 0,
            "categories": [{"name": name.title(), "value": value} for name, value in category_counts.items()],
            "trend": [],
        }


store = DemoStore()

