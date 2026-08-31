from app.ml.model import predict_clause
from app.services.clause_extractor import extract_clauses


def determine_priority(category: str) -> str | None:
    if category == "FAIR":
        return None
    if category == "TERMINATE_CONTRACT":
        return "HIGH"
    if category == "REMOVE_CONTENT":
        return "MEDIUM"
    if category == "UNBALANCED_DELEGATION":
        return "MEDIUM"
    if category == "OTHER":
        return "MEDIUM"
    return "MEDIUM"


def get_flag_reason(category: str) -> str | None:
    reasons = {
        "TERMINATE_CONTRACT": (
            "The clause gives a party authority to suspend, "
            "restrict, modify, or terminate access or the agreement."
        ),
        "REMOVE_CONTENT": (
            "The clause permits content removal based on "
            "broad or subjective criteria."
        ),
        "UNBALANCED_DELEGATION": (
            "The clause may create an uneven allocation "
            "of contractual control."
        ),
        "OTHER": (
            "The clause contains a contractual pattern "
            "that may deserve additional review."
        ),
    }
    return reasons.get(category)

def calculate_risk_score(findings: list[dict]) -> int:
    """
    Calculates a weighted Risk Score out of 100.
    Weights: HIGH = 3, MEDIUM = 1, FAIR = 0.
    Score is a percentage of the maximum possible risk.
    """
    if not findings:
        return 0

   
    max_risk = len(findings) * 3

  
    actual_risk = 0
    for finding in findings:
        if finding["priority"] == "HIGH":
            actual_risk += 3
        elif finding["priority"] == "MEDIUM":
            actual_risk += 1

    risk_score = int((actual_risk / max_risk) * 100)
    return risk_score

def analyze_agreement(text: str) -> dict:
    clauses = extract_clauses(text)
    findings = []

    for index, clause in enumerate(clauses, start=1):
        prediction = predict_clause(clause)
        category = prediction["risk_category"]
        priority = determine_priority(category)
        is_flagged = category != "FAIR"

        findings.append(
            {
                "clause_number": index,
                "text": clause,
                "category": category,
                "priority": priority,
                "is_flagged": is_flagged,
                "reason": get_flag_reason(category),
            }
        )

    total_clauses = len(findings)
    flagged = [finding for finding in findings if finding["is_flagged"]]
    high = [finding for finding in flagged if finding["priority"] == "HIGH"]
    medium = [finding for finding in flagged if finding["priority"] == "MEDIUM"]
    flagged_count = len(flagged)

    flagged_percentage = (
        (flagged_count / total_clauses) * 100 if total_clauses else 0
    )

    return {
        "total_clauses": total_clauses,
        "flagged_count": flagged_count,
        "flagged_percentage": round(flagged_percentage, 2),
        "high_priority": len(high),
        "medium_priority": len(medium),
        "risk_score": calculate_risk_score(findings),  
        "findings": findings,
    }