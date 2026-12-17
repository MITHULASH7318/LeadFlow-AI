from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.database.models import Lead


def normalize_email(email: str | None) -> str | None:
    """Normalize email addresses for reliable matching."""
    if not email:
        return None
    return email.strip().casefold()


def normalize_phone(phone: str | None) -> str | None:
    """Normalize phone numbers by retaining digits only."""
    if not phone:
        return None

    digits = "".join(char for char in phone if char.isdigit())
    return digits or None


def find_duplicate_lead(
    db: Session,
    email: str | None = None,
    phone: str | None = None,
) -> Lead | None:
    """
    Find an existing person across channels.

    Email and phone are treated as identity signals.
    If neither is available, do not guess based on message text.
    """
    normalized_email = normalize_email(email)
    normalized_phone = normalize_phone(phone)

    conditions = []

    if normalized_email:
        conditions.append(
            func.lower(Lead.email) == normalized_email
        )

    if normalized_phone:
        # Compare normalized digits in Python after retrieving
        # records with a stored phone number.
        phone_records = (
            db.query(Lead)
            .filter(Lead.phone.isnot(None))
            .all()
        )

        for lead in phone_records:
            if normalize_phone(lead.phone) == normalized_phone:
                return lead

    if conditions:
        match = (
            db.query(Lead)
            .filter(or_(*conditions))
            .order_by(Lead.created_at.asc())
            .first()
        )
        if match:
            return match

    return None


def merge_contact_details(
    lead: Lead,
    email: str | None = None,
    phone: str | None = None,
    full_name: str | None = None,
) -> Lead:
    """
    Fill missing contact details on an existing lead.
    Never overwrite an existing contact detail with a blank value.
    """
    if email and not lead.email:
        lead.email = email.strip()

    if phone and not lead.phone:
        lead.phone = phone.strip()

    if full_name and not lead.full_name:
        lead.full_name = full_name.strip()

    return lead