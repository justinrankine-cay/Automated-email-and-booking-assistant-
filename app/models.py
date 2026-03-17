"""
Pydantic data models for Cayman Exclusive Charters booking assistant.
"""
from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class ResponseType(str, Enum):
    """Classification of inbound inquiry intent."""
    AVAILABILITY = "availability"
    PRICING = "pricing"
    BOOKING_INTENT = "booking_intent"
    NO_DATE = "no_date"


class SlotLabel(str, Enum):
    """Human-readable charter slot identifiers."""
    MORNING = "Morning Charter (9:00 AM – 1:00 PM)"
    AFTERNOON = "Afternoon Charter (2:00 PM – 6:00 PM)"
    FULL_DAY_10_4 = "Full-Day Charter (10:00 AM – 4:00 PM)"
    FULL_DAY_11_5 = "Full-Day Charter (11:00 AM – 5:00 PM)"
    FULL_DAY_11_6 = "Full-Day Charter (11:00 AM – 6:00 PM)"


class CommissionStatus(str, Enum):
    UNPAID = "unpaid"
    PAID = "paid"


# ---------------------------------------------------------------------------
# Inbound Webhook Payload
# ---------------------------------------------------------------------------

class InboundEmailPayload(BaseModel):
    """Payload received from email webhook providers (SendGrid, Mailgun, Zapier, etc.)."""
    sender: str = Field(..., description="Full sender string, e.g. 'John Doe <john@example.com>'")
    subject: str = Field(default="", description="Email subject line")
    body: str = Field(default="", description="Plain-text email body")
    message_id: Optional[str] = Field(default=None, description="Provider message ID for dedup")
    # Optional concierge context injected by Zapier automations
    concierge_name: Optional[str] = Field(default=None)
    concierge_email: Optional[str] = Field(default=None)
    concierge_commission_rate: Optional[float] = Field(default=None)


# ---------------------------------------------------------------------------
# Parsed Inquiry
# ---------------------------------------------------------------------------

class ParsedInquiry(BaseModel):
    """Structured result of parsing a raw inbound email."""
    guest_email: str
    guest_first_name: Optional[str] = None
    requested_date: Optional[date] = None
    preferred_slot: Optional[str] = None          # e.g. "morning", "afternoon", "full day"
    guest_count: Optional[int] = None
    response_type: ResponseType = ResponseType.AVAILABILITY
    raw_subject: str = ""
    raw_body: str = ""


# ---------------------------------------------------------------------------
# Charter Slot
# ---------------------------------------------------------------------------

class CharterSlot(BaseModel):
    """A bookable charter time slot on a specific date."""
    label: str                        # Human-readable e.g. "Morning Charter (9:00 AM – 1:00 PM)"
    start_hour: int                   # 24h
    start_minute: int
    end_hour: int
    end_minute: int
    duration_hours: float

    def start_time_str(self) -> str:
        hour = self.start_hour % 12 or 12
        ampm = "AM" if self.start_hour < 12 else "PM"
        return f"{hour}:{self.start_minute:02d} {ampm}"

    def end_time_str(self) -> str:
        hour = self.end_hour % 12 or 12
        ampm = "AM" if self.end_hour < 12 else "PM"
        return f"{hour}:{self.end_minute:02d} {ampm}"


# ---------------------------------------------------------------------------
# Pricing
# ---------------------------------------------------------------------------

class PricingQuote(BaseModel):
    """Calculated price breakdown for a charter."""
    duration_hours: float
    guest_count: int
    base_rate_per_hour: float
    base_total: float
    extra_guests: int
    extra_guest_fee: float
    subtotal: float
    service_charge_rate: float
    service_charge: float
    total: float
    deposit_amount: float


# ---------------------------------------------------------------------------
# Availability Result
# ---------------------------------------------------------------------------

class AvailabilityResult(BaseModel):
    """Result of checking availability for a requested date."""
    requested_date: date
    available_slots: list[CharterSlot] = Field(default_factory=list)
    is_available: bool = False
    next_available_date: Optional[date] = None
    next_available_slots: list[CharterSlot] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Commission
# ---------------------------------------------------------------------------

class ConciergeCommission(BaseModel):
    """Record of a concierge referral commission."""
    concierge_name: str
    concierge_email: str
    guest_name: str
    charter_date: date
    charter_total: float
    commission_rate: float = 0.10
    commission_amount: float = 0.0
    status: CommissionStatus = CommissionStatus.UNPAID
    created_at: datetime = Field(default_factory=datetime.utcnow)
    paid_at: Optional[datetime] = None

    def model_post_init(self, __context) -> None:
        if self.commission_amount == 0.0:
            self.commission_amount = round(self.charter_total * self.commission_rate, 2)


class CommissionReminder(BaseModel):
    """Scheduled commission reminder record."""
    commission_id: str
    concierge_email: str
    concierge_name: str
    guest_name: str
    charter_date: date
    commission_amount: float
    reminder_day: int          # 0 = same day, 3 = 3 days later, 7 = 7 days later
    sent: bool = False
    scheduled_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# Webhook / API Response
# ---------------------------------------------------------------------------

class WebhookResponse(BaseModel):
    """Standard API response envelope."""
    success: bool
    message: str
    response_type: Optional[str] = None
    guest_email: Optional[str] = None
    email_sent: bool = False
    duplicate_skipped: bool = False
    detail: Optional[dict] = None
