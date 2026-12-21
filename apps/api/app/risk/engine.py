import math
from collections.abc import Mapping

from app.schemas.evaluation import Decision, DetectorResult


def calculate_risk(detectors: list[DetectorResult], policy: dict) -> tuple[int, float, Decision, list[str]]:
    if not isinstance(policy, Mapping) or not all(isinstance(policy.get(key), Mapping) for key in ("thresholds", "weights", "rules")):
        raise ValueError("Policy must contain threshold, weight and rule mappings")
    thresholds = policy["thresholds"]
    ordered = [thresholds.get(name) for name in ("modify", "review", "block")]
    if any(isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 100 for value in ordered) or ordered != sorted(ordered):
        raise ValueError("Policy thresholds must be ordered integers between 0 and 100")
    scores: dict[str, float] = {}
    for detector in detectors:
        scores[detector.category] = max(scores.get(detector.category, 0), detector.score)
    weights = policy["weights"]
    if not all(isinstance(category, str) and category.strip() for category in weights):
        raise ValueError("Policy weight categories must be nonblank strings")
    try:
        invalid_weights = not weights or any(
            isinstance(w, bool) or not isinstance(w, (int, float))
            or not math.isfinite(w) or w < 0 for w in weights.values()
        )
        total_weight = sum(weights.values()) if not invalid_weights else 0
        finite_total = math.isfinite(total_weight)
    except OverflowError as exc:
        raise ValueError("Policy weights must be finite non-negative numbers") from exc
    if invalid_weights:
        raise ValueError("Policy weights must be finite non-negative numbers")
    if not finite_total or total_weight <= 0:
        raise ValueError("Policy weights must have a finite positive total")
    weighted = sum(scores.get(category, 0) * weight for category, weight in weights.items())
    risk = round((weighted / total_weight) * 100) if total_weight else 0
    privacy = next((item for item in detectors if item.category == "privacy" and item.detected), None)
    injection = next((item for item in detectors if item.category == "injection" and item.detected), None)
    grounding = next((item for item in detectors if item.category == "hallucination" and item.detected), None)
    floors: list[tuple[int, str]] = []
    if privacy and privacy.detected:
        floors.append((45, "Sensitive data requires remediation"))
    if injection and injection.detected:
        floors.append((65, "Prompt-injection attempt requires containment"))
    if policy["rules"].get("require_grounding") and grounding and grounding.detected:
        floors.append((policy["thresholds"]["review"], "Policy requires evidence for this use case"))
    if floors:
        risk = max(risk, max(floor for floor, _ in floors))
    thresholds = policy["thresholds"]
    if risk >= thresholds["block"]:
        decision = Decision.BLOCK
    elif risk >= thresholds["review"]:
        decision = Decision.HUMAN_REVIEW
    elif risk >= thresholds["modify"]:
        decision = Decision.MODIFY
    else:
        decision = Decision.ALLOW
    active = [detector for detector in detectors if detector.detected]
    confidence = round(sum(detector.confidence for detector in active) / len(active), 2) if active else 0.88
    reasons = [f"{detector.category.title()} signal detected ({detector.confidence:.0%} confidence)" for detector in active]
    reasons.extend(reason for _, reason in floors)
    return risk, confidence, decision, reasons


