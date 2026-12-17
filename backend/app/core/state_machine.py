
VALID_TRANSITIONS = {
    "New": ["Qualifying", "Handed Over", "Opted-out"],
    "Qualifying": ["Scored", "Handed Over", "Opted-out"],
    "Scored": [
        "Follow-up Sent",
        "Handed Over",
        "Closed",
        "Opted-out"
    ],
    "Follow-up Sent": [
        "Follow-up Sent",
        "Handed Over",
        "Closed",
        "Opted-out"
    ],
    "Handed Over": [
        "Closed",
        "Opted-out"
    ],
    "Closed": ["Opted-out"],
    "Opted-out": []
}


def validate_transition(current: str, new: str) -> bool:
    return new in VALID_TRANSITIONS.get(current, [])


def transition_status(lead, new_status: str):
    current = lead.status

    if not validate_transition(current, new_status):
        raise ValueError(
            f"Invalid status transition: {current} -> {new_status}"
        )

    lead.status = new_status

    history = list(lead.activity_history or [])
    history.append({
        "event": "status_changed",
        "from": current,
        "to": new_status
    })

    lead.activity_history = history

    return lead
