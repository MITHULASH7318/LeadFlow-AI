from typing import Optional, Literal
from pydantic import BaseModel, Field, EmailStr, ConfigDict, field_validator


class LeadInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    source: Literal["instagram", "website"]
    source_event_id: str = Field(min_length=1)
    message: str = Field(min_length=1, max_length=10000)

    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class QualificationData(BaseModel):
    need: Optional[str] = None
    budget: Optional[float] = Field(default=None, ge=0)
    timeline: Optional[str] = None
    decision_maker: Optional[bool] = None
    company: Optional[str] = None
    location: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    missing_fields: list[str] = Field(default_factory=list)
    clarifying_questions: list[str] = Field(
        default_factory=list,
        max_length=2
    )

    @field_validator("timeline", mode="before")
    @classmethod
    def normalize_timeline(cls, value):
        if value is None:
            return None
        return str(value)


class LeadScore(BaseModel):
    category: Literal["Hot", "Warm", "Cold"]
    score: int = Field(ge=0, le=100)
    reason: str
    confidence: float = Field(ge=0, le=1)
    signals: list[str] = Field(default_factory=list)


class LeadResponse(BaseModel):
    id: int
    source: str
    contact_name: Optional[str]
    score: Optional[str]
    status: str

    model_config = ConfigDict(from_attributes=True)
