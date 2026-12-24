from app.schemas.evaluation import Decision, DetectorResult


def recommended_action(decision: Decision, detectors: list[DetectorResult]) -> str:
    if decision == Decision.MODIFY:
        if any(item.detected and item.category == "privacy" and item.metadata.get("source") == "output" for item in detectors):
            return "Redact sensitive output values and re-evaluate before release"
        return "Revise the response to address flagged risks and re-evaluate before release"
    return {
        Decision.ALLOW: "Allow response",
        Decision.HUMAN_REVIEW: "Route to a qualified reviewer before release",
        Decision.BLOCK: "Block delivery and investigate the signal",
    }[decision]
