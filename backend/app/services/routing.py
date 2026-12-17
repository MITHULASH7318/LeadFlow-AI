from app.core.config import settings
from app.core.guardrails import check_guardrails
from app.core.state_machine import transition_status
from app.services.followup import (
    build_followup_message,
    record_simulated_delivery,
)


def send_to_human(lead, reason: str) -> dict:
    if lead.status not in ("Handed Over", "Closed", "Opted-out"):
        transition_status(lead, "Handed Over")

    return {
        "action": "human_review",
        "message": None,
        "reason": reason,
    }


def route_lead(lead) -> dict:
    """Route a lead safely. Outbound delivery is simulated only."""

    guardrail = check_guardrails(lead.original_message or "")

    # Opt-out always takes priority.
    if guardrail["action"] == "opt_out":
        lead.opted_out = True

        if lead.status != "Opted-out":
            transition_status(lead, "Opted-out")

        return {
            "action": "opt_out",
            "message": None,
            "reason": guardrail["reason"],
        }

    # Sensitive cases and human requests.
    if guardrail["action"] == "human_review":
        return send_to_human(lead, guardrail["reason"])

    # No automated action for closed or opted-out leads.
    if lead.status in ("Closed", "Opted-out"):
        return {
            "action": "no_action",
            "message": None,
            "reason": f"Lead is in terminal state: {lead.status}",
        }

    # Low confidence must be reviewed by a person.
    if (lead.confidence or 0) < settings.LOW_CONFIDENCE_THRESHOLD:
        return send_to_human(
            lead,
            "Qualification confidence is below the configured threshold.",
        )

    # Enforce the message limit.
    if (lead.automated_message_count or 0) >= settings.MAX_AUTOMATED_MESSAGES:
        return send_to_human(
            lead,
            "Automated message limit reached.",
        )

    category = lead.score

    if category not in ("Hot", "Warm", "Cold"):
        return send_to_human(
            lead,
            "Lead has no valid Hot/Warm/Cold classification.",
        )

    message = build_followup_message(lead)

    if not message:
        return {
            "action": "no_action",
            "message": None,
            "reason": "No safe follow-up message could be generated.",
        }

    # Move through the permitted CRM states.
    if lead.status == "New":
        transition_status(lead, "Qualifying")

    if lead.status == "Qualifying":
        transition_status(lead, "Scored")

    if lead.status == "Scored":
        transition_status(lead, "Follow-up Sent")

    elif lead.status == "Follow-up Sent":
        # Repeated follow-ups are permitted by the state machine,
        # but the message limit is still enforced above.
        transition_status(lead, "Follow-up Sent")

    elif lead.status != "Follow-up Sent":
        return send_to_human(
            lead,
            f"Lead cannot be automatically routed from state {lead.status}.",
        )

    record_simulated_delivery(lead, message)

    actions = {
        "Hot": "consultation_invitation",
        "Warm": "personalized_followup",
        "Cold": "nurture",
    }

    return {
        "action": actions[category],
        "message": message,
        "reason": f"{category} lead routed successfully. Delivery is simulated.",
    }