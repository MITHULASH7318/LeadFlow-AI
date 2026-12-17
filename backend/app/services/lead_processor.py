from datetime import datetime, timezone
import logging

from sqlalchemy.orm import Session

from app.agents.qualification import qualify_lead
from app.agents.scoring import score_lead
from app.core.guardrails import check_guardrails
from app.core.state_machine import transition_status
from app.database.models import Lead, WebhookEvent, ErrorQueue
from app.schemas.lead import LeadInput
from app.services.deduplication import (
    find_duplicate_lead,
    merge_contact_details,
)
from app.services.routing import route_lead

logger = logging.getLogger(__name__)


def add_activity(lead: Lead, event: str, details: dict | None = None):
    history = list(lead.activity_history or [])

    history.append({
        "event": event,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "details": details or {},
    })

    lead.activity_history = history


def process_lead(payload: LeadInput, db: Session) -> dict:
    """
    Shared Instagram and website lead-processing pipeline.

    Repeated source events are idempotent.
    Cross-channel identity matching uses email or phone.
    Outbound actions are simulated only.
    """

    event_key = f"{payload.source}:{payload.source_event_id}"

    # Check whether this exact webhook event was already processed.
    existing_event = (
        db.query(WebhookEvent)
        .filter(WebhookEvent.event_id == event_key)
        .first()
    )

    if existing_event:
        return {
            "success": True,
            "duplicate_event": True,
            "lead_id": existing_event.lead_id,
            "message": "Webhook event already processed; no action repeated.",
        }

    try:
        event = WebhookEvent(
            source=payload.source,
            event_id=event_key,
            status="processing",
        )
        db.add(event)
        db.flush()

        # Search for the same person across channels.
        lead = find_duplicate_lead(
            db,
            email=str(payload.email) if payload.email else None,
            phone=payload.phone,
        )

        if lead:
            merge_contact_details(
                lead,
                email=str(payload.email) if payload.email else None,
                phone=payload.phone,
                full_name=payload.full_name,
            )

            add_activity(
                lead,
                "cross_channel_duplicate",
                {
                    "incoming_source": payload.source,
                    "incoming_event_id": payload.source_event_id,
                },
            )

            # A new opt-out must be respected even on an existing lead.
            guardrail = check_guardrails(payload.message)

            if guardrail["action"] == "opt_out":
                lead.opted_out = True
                if lead.status != "Opted-out":
                    transition_status(lead, "Opted-out")

                event.status = "processed"
                event.lead_id = lead.id
                db.commit()

                return {
                    "success": True,
                    "duplicate_lead": True,
                    "lead_id": lead.id,
                    "action": "opt_out",
                    "message": "Opt-out recorded. No follow-up sent.",
                }

            event.status = "processed"
            event.lead_id = lead.id
            db.commit()

            return {
                "success": True,
                "duplicate_lead": True,
                "lead_id": lead.id,
                "action": "existing_lead_updated",
                "message": (
                    "Existing lead matched across channels. "
                    "No duplicate CRM record or follow-up created."
                ),
            }

        # Create a new CRM lead.
        lead = Lead(
            source=payload.source,
            source_event_id=payload.source_event_id,
            full_name=payload.full_name,
            email=str(payload.email) if payload.email else None,
            phone=payload.phone,
            original_message=payload.message,
            status="New",
            owner="AI Agent",
            activity_history=[],
        )

        db.add(lead)
        db.flush()

        add_activity(
            lead,
            "lead_captured",
            {"source": payload.source},
        )

        # Apply opt-out and sensitive-case guardrails before LLM calls.
        guardrail = check_guardrails(payload.message)

        if guardrail["action"] == "opt_out":
            lead.opted_out = True
            transition_status(lead, "Opted-out")

            event.status = "processed"
            event.lead_id = lead.id
            db.commit()

            return {
                "success": True,
                "lead_id": lead.id,
                "action": "opt_out",
                "message": "Opt-out recorded. No automated follow-up sent.",
            }

        if guardrail["action"] == "human_review":
            transition_status(lead, "Handed Over")
            lead.owner = "Human Review"

            add_activity(
                lead,
                "human_review_required",
                {"reason": guardrail["reason"]},
            )

            event.status = "processed"
            event.lead_id = lead.id
            db.commit()

            return {
                "success": True,
                "lead_id": lead.id,
                "action": "human_review",
                "message": guardrail["reason"],
            }

        # Capture -> Qualify.
        transition_status(lead, "Qualifying")

        qualification = qualify_lead(
            payload.message,
            {
                "full_name": payload.full_name,
                "email": str(payload.email) if payload.email else None,
                "phone": payload.phone,
            },
        )

        lead.need = qualification.need
        lead.budget = qualification.budget
        lead.timeline = qualification.timeline
        lead.decision_maker = qualification.decision_maker
        lead.company = qualification.company
        lead.location = qualification.location

        # Use verified input contact details where available.
        lead.full_name = (
            payload.full_name or qualification.contact_name
        )
        lead.email = (
            str(payload.email)
            if payload.email
            else (
                str(qualification.contact_email)
                if qualification.contact_email else None
            )
        )
        lead.phone = payload.phone or qualification.contact_phone

        add_activity(
            lead,
            "lead_qualified",
            {
                "missing_fields": qualification.missing_fields,
                "clarifying_questions": qualification.clarifying_questions,
            },
        )

        # Score.
        result = score_lead(qualification)

        lead.score = result.category
        lead.score_value = result.score
        lead.reason = result.reason
        lead.confidence = result.confidence
        lead.signals = result.signals

        transition_status(lead, "Scored")

        add_activity(
            lead,
            "lead_scored",
            {
                "category": result.category,
                "score": result.score,
                "confidence": result.confidence,
                "reason": result.reason,
            },
        )

        # Route and simulate the appropriate action.
        routing_result = route_lead(lead)

        if routing_result["action"] == "human_review":
            lead.owner = "Human Review"

        add_activity(
            lead,
            "lead_routed",
            {
                "action": routing_result["action"],
                "reason": routing_result["reason"],
            },
        )

        event.status = "processed"
        event.lead_id = lead.id

        db.commit()
        db.refresh(lead)

        return {
            "success": True,
            "lead_id": lead.id,
            "source": lead.source,
            "score": lead.score,
            "score_value": lead.score_value,
            "confidence": lead.confidence,
            "status": lead.status,
            "action": routing_result["action"],
            "message": routing_result["message"],
            "reason": routing_result["reason"],
            "missing_fields": qualification.missing_fields,
            "clarifying_questions": qualification.clarifying_questions,
        }

    except Exception as exc:
        db.rollback()
        logger.exception("Lead processing failed")

        # Persist the failure for later inspection/retry.
        try:
            error = ErrorQueue(
                operation="process_lead",
                payload=payload.model_dump(mode="json"),
                error_message=str(exc)[:4000],
                retry_count=0,
                status="pending",
            )
            db.add(error)
            db.commit()
        except Exception:
            db.rollback()
            logger.exception("Could not persist error queue entry")

        return {
            "success": False,
            "error": "Lead processing failed. The failure was logged where possible.",
            "detail": str(exc),
        }