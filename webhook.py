import hmac
import logging
from config import WEBHOOK_SECRET
from email_parser import parse_webhook_payload
from ai import analyze_email, generate_response
from calendar_client import check_availability
from gmail_client import send_email

logger = logging.getLogger(__name__)


def verify_secret(provided: str) -> bool:
    """Constant-time comparison against the configured webhook secret."""
    if not WEBHOOK_SECRET:
        return True  # no secret configured — allow all (not recommended for production)
    return hmac.compare_digest(WEBHOOK_SECRET, provided)


def _format_availability(availability: dict) -> str:
    if "error" in availability:
        return f"Calendar check failed: {availability['error']}"
    date = availability.get("date", "the requested date")
    if availability.get("is_busy"):
        slots = availability.get("booked_slots", [])
        detail = ", ".join(
            f"{s.get('summary')} ({s.get('start')} – {s.get('end')})" for s in slots
        )
        return f"{date} has existing bookings: {detail}"
    return f"{date} is currently available."


async def process_email_webhook(data: dict, content_type: str = "application/json") -> dict:
    """Full processing pipeline: parse → analyse → check calendar → reply."""
    email = parse_webhook_payload(content_type, data)

    sender = email.get("from_email", "")
    subject = email.get("subject", "")
    body = email.get("body", "")
    message_id = email.get("message_id", "")

    if not sender or not body:
        logger.warning("Webhook skipped — missing sender or body")
        return {"status": "skipped", "reason": "missing_fields"}

    logger.info("Processing email from %s — %s", sender, subject)

    # 1. Extract intent and booking details
    booking_details = analyze_email(subject, body, sender)
    intent = booking_details.get("intent", "general_inquiry")
    logger.info("Intent: %s | Details: %s", intent, booking_details)

    # 2. Check calendar if a date was mentioned
    availability_info = None
    if booking_details.get("requested_date"):
        avail = check_availability(
            booking_details["requested_date"],
            booking_details.get("duration_hours", 4),
        )
        availability_info = _format_availability(avail)

    # 3. Generate AI response
    reply_body = generate_response(
        subject=subject,
        body=body,
        sender=sender,
        booking_details=booking_details,
        availability_info=availability_info,
    )

    # 4. Send reply
    sent = send_email(
        to=sender,
        subject=subject,
        body=reply_body,
        reply_to_message_id=message_id,
    )

    return {
        "status": "processed",
        "intent": intent,
        "email_sent": sent,
        "booking_details": booking_details,
    }
