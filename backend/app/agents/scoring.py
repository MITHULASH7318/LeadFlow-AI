
import re

from app.schemas.lead import QualificationData, LeadScore


GENERIC_NEEDS = {
    "information",
    "information about company services",
    "company information",
    "general inquiry",
    "learn more",
    "browsing",
    "exploring",
    "not sure",
    "unknown",
}


def has_specific_business_need(need: str | None) -> bool:
    """Award need points only for a concrete business requirement."""
    if not need:
        return False

    normalized = re.sub(r"\s+", " ", need.strip().lower())

    if normalized in GENERIC_NEEDS:
        return False

    generic_phrases = [
        "information about",
        "learn more about",
        "just browsing",
        "general information",
        "exploring your services",
    ]

    if any(phrase in normalized for phrase in generic_phrases):
        return False

    return len(normalized.split()) >= 3


def score_lead(data: QualificationData, confidence: float = 0.90):
    points = 0
    signals = []

    # Specific business requirement: 25
    if has_specific_business_need(data.need):
        points += 25
        signals.append("Specific business need identified")
    else:
        signals.append("Specific business need not established")

    # Explicit budget: 20
    if data.budget is not None:
        points += 20
        signals.append("Budget disclosed")

    # Timeline urgency: maximum 20
    timeline = (data.timeline or "").lower()

    if any(word in timeline for word in [
        "immediate", "urgent", "asap", "this week",
        "within 7 days", "within 30 days"
    ]):
        points += 20
        signals.append("Urgent timeline")
    elif any(word in timeline for word in [
        "month", "quarter", "soon", "30-60 days"
    ]):
        points += 12
        signals.append("Near-term timeline")
    elif data.timeline:
        points += 5
        signals.append("Future timeline disclosed")

    # Decision-making authority: 15
    if data.decision_maker is True:
        points += 15
        signals.append("Decision-maker confirmed")
    elif data.decision_maker is None:
        signals.append("Decision-making authority unknown")

    # Company identity: 10
    if data.company:
        points += 10
        signals.append("Company identified")

    # Contactability: 10
    if data.contact_email or data.contact_phone:
        points += 10
        signals.append("Contact details available")

    # Classification
    if points >= 70:
        category = "Hot"
    elif points >= 40:
        category = "Warm"
    else:
        category = "Cold"

    reason = (
        f"{category} lead with {points}/100 points. "
        f"Signals: {', '.join(signals)}."
    )

    return LeadScore(
        category=category,
        score=points,
        reason=reason,
        confidence=confidence,
        signals=signals
    )
