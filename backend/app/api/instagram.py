from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.schemas.lead import LeadInput
from app.services.lead_processor import process_lead

router = APIRouter(prefix="/api/v1/webhooks/instagram", tags=["Instagram Webhook"])


@router.post("")
def instagram_webhook(payload: LeadInput, db: Session = Depends(get_db)):
    normalized = payload.model_copy(update={"source": "instagram"})
    return process_lead(normalized, db)