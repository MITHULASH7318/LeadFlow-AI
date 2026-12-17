from datetime import datetime, timezone

from app.core.guardrails import detect_opt_out


def build_followup_message(lead) -> str | None:
    message_text = lead.original_message or ""

    if lead.opted_out or detect_opt_out(message_text):
        return None

    name = lead.full_name or "there"
    need = lead.need or "your requirements"
    category = lead.score

    if category == "Hot":
        return (
            f"Hi {name}, thanks for reaching out about {need}. "
            "We'd be happy to arrange a consultation with our team. "
            "What day and time would work best for you? "
            "Our team will confirm the meeting details."
        )

    if category == "Warm":
        return (
            f"Hi {name}, thanks for your interest in {need}. "
            "We'd be glad to understand your requirements better. "
            "Could you share a little more about your timeline "
            "and what you're looking to achieve?"
        )

    if category == "Cold":
        return (
            f"Hi {name}, thank you for contacting us. "
            f"We've recorded your interest in {need}. "
            "You can reach out whenever you're ready to explore "
            "your requirements further."
        )

    return None


def record_simulated_delivery(lead, message: str) -> None:
    if lead.opted_out or not message:
        return

    history = list(lead.activity_history or [])

    history.append({
        "event": "simulated_followup",
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "delivery": "simulated",
    })

    lead.activity_history = history
    lead.automated_message_count = (
        (lead.automated_message_count or 0) + 1
    )