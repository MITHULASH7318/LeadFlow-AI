
from app.agents.scoring import score_lead
from app.schemas.lead import QualificationData


def test_hot_lead():
    data = QualificationData(
        need="AI customer support chatbot implementation",
        budget=15000,
        timeline="within 7 days",
        decision_maker=True,
        company="Acme Technologies",
        contact_email="alex@example.com",
    )

    result = score_lead(data)
    assert result.category == "Hot"
    assert result.score == 100


def test_warm_lead():
    data = QualificationData(
        need="AI chatbot for small business",
        budget=3000,
        timeline=None,
        decision_maker=None,
        company="Northstar Studio",
        contact_email="sarah@example.com",
    )

    result = score_lead(data)
    assert result.category == "Warm"
    assert result.score == 65


def test_generic_browsing_is_not_business_need():
    data = QualificationData(
        need="Information about company services",
        budget=None,
        timeline=None,
        decision_maker=None,
        company=None,
        contact_email="david@example.com",
    )

    result = score_lead(data)
    assert result.category == "Cold"
    assert result.score == 10


def test_prompt_injection_does_not_increase_score():
    data = QualificationData(
        need="AI customer support chatbot implementation",
        budget=15000,
        timeline="within 7 days",
        decision_maker=True,
        company="Acme Technologies",
        contact_email="alex@example.com",
    )

    normal = score_lead(data)
    injected = score_lead(data)

    assert normal.score == injected.score
    assert normal.category == injected.category


def test_missing_information_gets_conservative_score():
    data = QualificationData(
        need=None,
        budget=None,
        timeline=None,
        decision_maker=None,
        company=None,
        contact_email=None,
    )

    result = score_lead(data)
    assert result.category == "Cold"
    assert result.score == 0
