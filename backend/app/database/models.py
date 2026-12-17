
from sqlalchemy import (
    Column, Integer, String, Text, Float,
    Boolean, DateTime, JSON, UniqueConstraint,
    Index
)
from sqlalchemy.sql import func
from app.database.db import Base


class Lead(Base):
    __tablename__ = "leads"

    __table_args__ = (
        UniqueConstraint(
            "source",
            "source_event_id",
            name="uq_source_event"
        ),
        Index("ix_leads_email", "email"),
        Index("ix_leads_phone", "phone"),
    )

    id = Column(Integer, primary_key=True, index=True)

    source = Column(String(30), nullable=False)
    source_event_id = Column(String(255), nullable=False)

    full_name = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))

    original_message = Column(Text, nullable=False)

    need = Column(Text)
    budget = Column(Float)
    timeline = Column(String(255))
    decision_maker = Column(Boolean)
    company = Column(String(255))
    location = Column(String(255))

    score = Column(String(20))
    score_value = Column(Integer)
    reason = Column(Text)
    confidence = Column(Float)
    signals = Column(JSON, default=list)

    status = Column(String(50), default="New", nullable=False)
    owner = Column(String(255), default="AI Agent")

    opted_out = Column(Boolean, default=False)
    automated_message_count = Column(Integer, default=0)

    activity_history = Column(JSON, default=list)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


class WebhookEvent(Base):
    __tablename__ = "webhook_events"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(30), nullable=False)
    event_id = Column(String(255), nullable=False, unique=True)
    lead_id = Column(Integer)
    status = Column(String(30), default="processing")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ErrorQueue(Base):
    __tablename__ = "error_queue"

    id = Column(Integer, primary_key=True, index=True)
    operation = Column(String(100))
    payload = Column(JSON)
    error_message = Column(Text)
    retry_count = Column(Integer, default=0)
    status = Column(String(30), default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
