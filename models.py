from datetime import datetime, timezone
import uuid
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class LeadCreate(BaseModel):
    name: str
    phone: str
    event_date: Optional[str] = None
    event_type: Optional[str] = None
    city: Optional[str] = None
    message: Optional[str] = ""
    source: Optional[str] = "enquiry_form"


class Lead(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    phone: str
    event_date: Optional[str] = None
    guest_count: Optional[int] = None
    budget_range: Optional[str] = None
    event_type: Optional[str] = None
    venue_name: Optional[str] = None
    services_needed: Optional[str] = None
    city: Optional[str] = None
    preferred_locations: Optional[str] = None
    message: Optional[str] = ""
    source: str = "enquiry_form"
    notified_email: bool = False
    notified_whatsapp: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ChatContact(BaseModel):
    name: Optional[str] = ""
    phone: str
    question: Optional[str] = ""
