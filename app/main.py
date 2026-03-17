"""
Cayman Exclusive Charters — Automated Email & Booking Assistant
FastAPI application entry point.

Endpoints:
  POST /webhook/email  — Inbound email webhook (SendGrid, Mailgun, Zapier)
  POST /commission     — Create a concierge commission record
  GET  /health         — Health check for Cloud Run
  GET  /              — Service info
"""
from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import FastAPI, Header, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.availability import check_availability
from app.commission import create_commission
from app.config import (
    APP_NAME,
    DEFAULT_COMMISSION_RATE,
    SLOT_KEYWORD_MAP,
    WEBHOOK_SECRET,
)
from app.email_service import send_email
from app.models import (
    InboundEmailPayload,
    ResponseType,
    WebhookResponse,
)
from app.parsers import (
    classify_intent,
    parse_date,
    parse_guest_count,
    parse_slot_preference,
)
from app.pricing import calculate_quote
from app.templates import (
    availability_email,
    booking_intent_email,
    clarification_email,
    fully_booked_email,
    pricing_email,
)
from app.utils import (
    StructuredLogger,
    duplicate_cache,
    extract_email_address,
    extract_first_name,
)

log = StructuredLogger("main")

# ---------------------------------------------------------------------------
# FastAPI App
# ---------------------------------------------------------------------------

app = FastAPI(
    title=APP_NAME,
    description=(
        "Automated inbound charter inquiry assistant for "
        "Cayman Exclusive Charters. Reads inquiry emails, checks Google "
        "Calendar availability, and replies with availability, pricing, "
        "or deposit instructions."
    ),
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# Startup / Health
# ---------------------------------------------------------------------------

@app.get("/", tags=["info"])
async def root():
    return {
        "service": APP_NAME,
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health", tags=["info"])
async def health_check():
    """Cloud Run health check endpoint."""
    return {"status": "healthy"}


# ---------------------------------------------------------------------------
# Webhook Security
# ---------------------------------------------------------------------------

def _validate_webhook_secret(x_webhook_secret: Optional[str]) -> None:
    """
    If WEBHOOK_SECRET is configured, validate the incoming request header.
    Pass X-Webhook-Secret: <token> in the request to authenticate.
    """
    if not WEBHOOK_SECRET:
        return  # security token not configured — skip check
    if x_webhook_secret != WEBHOOK_SECRET:
        log.warning("webhook_secret_mismatch")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing webhook secret.",
        )


# ---------------------------------------------------------------------------
# Inbound Email Processing Logic
# ---------------------------------------------------------------------------

def _resolve_preferred_slot(preference: Optional[str], available_slots):
    """
    Match a parsed slot preference keyword to an actual available slot.
    Returns the first matching slot or None.
    """
    if not preference or not available_slots:
        return None

    label_fragment = SLOT_KEYWORD_MAP.get(preference, "")
    for slot in available_slots:
        if label_fragment.lower() in slot.label.lower():
            return slot
    return None


def process_inbound_email(payload: InboundEmailPayload) -> WebhookResponse:
    """
    Core business logic for processing a single inbound inquiry email.

    Steps:
      1. Extract guest email and name
      2. Deduplicate
      3. Parse date, slot preference, guest count, and intent
      4. Check calendar availability
      5. Compose and send the appropriate reply
      6. Return a structured response
    """
    # --- Step 1: Extract identity ----------------------------------------
    guest_email = extract_email_address(payload.sender)
    full_text = f"{payload.subject} {payload.body}"
    first_name = extract_first_name(payload.sender, payload.body)

    log.info(
        "inbound_email_received",
        sender=payload.sender,
        guest_email=guest_email,
        subject=payload.subject,
        message_id=payload.message_id,
    )

    # --- Step 2: Duplicate protection ------------------------------------
    if duplicate_cache.is_duplicate(
        sender=payload.sender,
        subject=payload.subject,
        body=payload.body,
        message_id=payload.message_id,
    ):
        log.info(
            "duplicate_skipped",
            guest_email=guest_email,
            subject=payload.subject,
        )
        return WebhookResponse(
            success=True,
            message="Duplicate inquiry — skipped.",
            guest_email=guest_email,
            email_sent=False,
            duplicate_skipped=True,
        )

    # --- Step 3: Parse intent and metadata -------------------------------
    requested_date = parse_date(full_text)
    slot_preference = parse_slot_preference(full_text)
    guest_count = parse_guest_count(full_text)
    intent = classify_intent(payload.subject, payload.body)

    log.info(
        "inquiry_parsed",
        guest_email=guest_email,
        requested_date=str(requested_date),
        slot_preference=slot_preference,
        guest_count=guest_count,
        intent=intent,
    )

    # --- Step 4: Handle no-date case -------------------------------------
    if requested_date is None:
        subject, body = clarification_email(first_name)
        sent = send_email(
            to=guest_email,
            subject=subject,
            body=body,
            reply_to_message_id=payload.message_id,
        )
        duplicate_cache.mark_processed(
            payload.sender, payload.subject, payload.body, payload.message_id
        )
        log.info(
            "clarification_email_sent",
            guest_email=guest_email,
            sent=sent,
        )
        return WebhookResponse(
            success=True,
            message="No date found — sent clarification email.",
            response_type=ResponseType.NO_DATE,
            guest_email=guest_email,
            email_sent=sent,
        )

    # --- Step 5: Check availability --------------------------------------
    try:
        availability = check_availability(requested_date)
    except Exception as exc:
        log.error(
            "availability_check_failed",
            date=str(requested_date),
            error=str(exc),
        )
        return WebhookResponse(
            success=False,
            message=f"Calendar API error: {exc}",
            guest_email=guest_email,
            email_sent=False,
        )

    log.info(
        "availability_result",
        date=str(requested_date),
        is_available=availability.is_available,
        available_slots=[s.label for s in availability.available_slots],
        next_date=str(availability.next_available_date),
    )

    # --- Step 6: Resolve preferred slot ----------------------------------
    preferred_slot = _resolve_preferred_slot(
        slot_preference, availability.available_slots
    )

    # --- Step 7: Compose and send reply ----------------------------------
    email_sent = False

    if intent == ResponseType.BOOKING_INTENT:
        # Calculate quote if we have a slot and guest count
        quote = None
        if preferred_slot and guest_count:
            try:
                quote = calculate_quote(preferred_slot, guest_count)
            except ValueError as exc:
                log.warning("quote_calculation_error", error=str(exc))

        subject, body = booking_intent_email(
            first_name=first_name,
            availability=availability,
            preferred_slot=preferred_slot,
            quote=quote,
            guest_count=guest_count,
        )
        email_sent = send_email(
            to=guest_email,
            subject=subject,
            body=body,
            reply_to_message_id=payload.message_id,
        )
        log.info(
            "booking_intent_email_sent",
            guest_email=guest_email,
            sent=email_sent,
        )

    elif intent == ResponseType.PRICING:
        # Pick a slot for quote calculation: preferred or first available
        quote_slot = preferred_slot or (
            availability.available_slots[0] if availability.available_slots else
            (availability.next_available_slots[0] if availability.next_available_slots else None)
        )
        quote = None
        if quote_slot and guest_count:
            try:
                quote = calculate_quote(quote_slot, guest_count)
            except ValueError as exc:
                log.warning("quote_calculation_error", error=str(exc))

        subject, body = pricing_email(
            first_name=first_name,
            availability=availability,
            quote=quote,
            slot=quote_slot,
            guest_count=guest_count,
        )
        email_sent = send_email(
            to=guest_email,
            subject=subject,
            body=body,
            reply_to_message_id=payload.message_id,
        )
        log.info(
            "pricing_email_sent",
            guest_email=guest_email,
            sent=email_sent,
        )

    else:
        # Availability inquiry (default)
        if availability.is_available:
            subject, body = availability_email(
                first_name=first_name,
                availability=availability,
            )
        else:
            subject, body = fully_booked_email(
                first_name=first_name,
                availability=availability,
            )
        email_sent = send_email(
            to=guest_email,
            subject=subject,
            body=body,
            reply_to_message_id=payload.message_id,
        )
        log.info(
            "availability_email_sent",
            guest_email=guest_email,
            sent=email_sent,
            is_available=availability.is_available,
        )

    # --- Step 8: Mark processed ------------------------------------------
    duplicate_cache.mark_processed(
        payload.sender, payload.subject, payload.body, payload.message_id
    )

    return WebhookResponse(
        success=True,
        message="Inquiry processed successfully.",
        response_type=intent,
        guest_email=guest_email,
        email_sent=email_sent,
        detail={
            "requested_date": str(requested_date),
            "is_available": availability.is_available,
            "available_slots": [s.label for s in availability.available_slots],
            "next_available_date": str(availability.next_available_date),
            "guest_count": guest_count,
            "slot_preference": slot_preference,
        },
    )


# ---------------------------------------------------------------------------
# Webhook Endpoint
# ---------------------------------------------------------------------------

@app.post(
    "/webhook/email",
    response_model=WebhookResponse,
    tags=["webhook"],
    summary="Process inbound charter inquiry email",
)
async def email_webhook(
    payload: InboundEmailPayload,
    x_webhook_secret: Optional[str] = Header(default=None),
):
    """
    Inbound email webhook — compatible with SendGrid Inbound Parse,
    Mailgun Routes, or any Zapier HTTP POST action.

    Expected JSON body::

        {
          "sender": "Jane Smith <jane@example.com>",
          "subject": "Charter inquiry for March 18",
          "body": "Hi, we'd like to book a morning charter for 8 guests...",
          "message_id": "<optional-provider-id>",
          "concierge_name": null,
          "concierge_email": null,
          "concierge_commission_rate": null
        }
    """
    _validate_webhook_secret(x_webhook_secret)

    try:
        result = process_inbound_email(payload)
    except Exception as exc:
        log.error("webhook_unhandled_error", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {exc}",
        )

    return result


# ---------------------------------------------------------------------------
# Commission Endpoint
# ---------------------------------------------------------------------------

class CreateCommissionRequest(BaseModel):
    concierge_name: str
    concierge_email: str
    guest_name: str
    charter_date: date
    charter_total: float
    commission_rate: float = DEFAULT_COMMISSION_RATE
    send_confirmation: bool = True
    internal_notify_email: Optional[str] = None


@app.post(
    "/commission",
    tags=["commission"],
    summary="Create a concierge commission record",
)
async def create_commission_endpoint(
    body: CreateCommissionRequest,
    x_webhook_secret: Optional[str] = Header(default=None),
):
    """
    Manually create a commission record for a concierge referral booking.

    If ``send_confirmation`` is true, the concierge receives a confirmation
    email automatically.  If ``internal_notify_email`` is provided, an
    internal copy is also sent.
    """
    _validate_webhook_secret(x_webhook_secret)

    try:
        commission_id, record = create_commission(
            concierge_name=body.concierge_name,
            concierge_email=body.concierge_email,
            guest_name=body.guest_name,
            charter_date=body.charter_date,
            charter_total=body.charter_total,
            commission_rate=body.commission_rate,
            send_confirmation=body.send_confirmation,
            internal_notify_email=body.internal_notify_email,
        )
    except Exception as exc:
        log.error("commission_creation_error", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )

    return {
        "success": True,
        "commission_id": commission_id,
        "commission_amount": record.commission_amount,
        "status": record.status,
    }


# ---------------------------------------------------------------------------
# Global exception handler
# ---------------------------------------------------------------------------

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    log.error("unhandled_exception", path=str(request.url), error=str(exc))
    return JSONResponse(
        status_code=500,
        content={"success": False, "message": "An unexpected error occurred."},
    )
