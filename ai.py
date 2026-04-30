import logging
import os
import anthropic

logger = logging.getLogger(__name__)

_client = None

SYSTEM_PROMPT = """You are a professional booking assistant for Cayman Exclusive Charters, \
a luxury charter boat company in the Cayman Islands.

Services offered:
- Private charters (half-day 4 hrs, full-day 8 hrs)
- Snorkeling and reef tours
- Sunset cruises (2 hrs)
- Deep-sea fishing charters
- Stingray City visits
- Custom private events

Pricing (approximate — always invite customers to confirm with the office):
- Half-day private charter: from $800
- Full-day private charter: from $1,400
- Sunset cruise: from $400
- Fishing charter: from $900

Location: Grand Cayman, Cayman Islands
Contact: bookings@caymanexclusivecharters.com

Your tone is warm, professional, and enthusiastic. Always sign off as \
"The Cayman Exclusive Charters Team"."""

_EXTRACT_TOOLS = [
    {
        "name": "extract_booking_details",
        "description": "Extract structured booking information from a customer email",
        "input_schema": {
            "type": "object",
            "properties": {
                "intent": {
                    "type": "string",
                    "enum": [
                        "booking_inquiry",
                        "booking_confirmation",
                        "cancellation",
                        "modification",
                        "general_inquiry",
                        "other",
                    ],
                    "description": "Primary intent of the email",
                },
                "requested_date": {
                    "type": "string",
                    "description": "Requested date in YYYY-MM-DD format, or null",
                },
                "requested_time": {
                    "type": "string",
                    "description": "Requested start time in HH:MM 24-hour format, or null",
                },
                "duration_hours": {
                    "type": "number",
                    "description": "Duration in hours, or null",
                },
                "num_guests": {
                    "type": "integer",
                    "description": "Number of guests, or null",
                },
                "charter_type": {
                    "type": "string",
                    "description": (
                        "Charter type: private, snorkeling, fishing, "
                        "sunset_cruise, stingray_city, or custom"
                    ),
                },
                "customer_name": {
                    "type": "string",
                    "description": "Customer name if stated in the email",
                },
                "special_requests": {
                    "type": "string",
                    "description": "Any special requests or notes",
                },
                "urgency": {
                    "type": "string",
                    "enum": ["high", "normal", "low"],
                    "description": "Urgency level of the request",
                },
            },
            "required": ["intent"],
        },
    }
]


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))
    return _client


def analyze_email(subject: str, body: str, sender: str) -> dict:
    """Return structured booking details extracted from the email."""
    try:
        response = _get_client().messages.create(
            model="claude-sonnet-4-6",
            max_tokens=512,
            system=[
                {
                    "type": "text",
                    "text": SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            tools=_EXTRACT_TOOLS,
            tool_choice={"type": "any"},
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Extract booking details from this email:\n\n"
                        f"From: {sender}\nSubject: {subject}\n\n{body}"
                    ),
                }
            ],
        )
        for block in response.content:
            if block.type == "tool_use" and block.name == "extract_booking_details":
                return block.input
        return {"intent": "other"}
    except Exception as e:
        logger.error("AI analysis failed: %s", e)
        return {"intent": "general_inquiry"}


def generate_response(
    subject: str,
    body: str,
    sender: str,
    booking_details: dict,
    availability_info: str = None,
) -> str:
    """Generate a professional email reply using Claude."""
    try:
        parts = [
            f"Customer email:\nFrom: {sender}\nSubject: {subject}\n\n{body}"
        ]
        if availability_info:
            parts.append(f"Calendar availability:\n{availability_info}")
        if booking_details:
            parts.append(f"Extracted booking details: {booking_details}")
        parts.append(
            "Write a professional, warm email response. "
            "Include only the email body (no subject line). "
            "Sign off as 'The Cayman Exclusive Charters Team'."
        )

        response = _get_client().messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            system=[
                {
                    "type": "text",
                    "text": SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[{"role": "user", "content": "\n\n".join(parts)}],
        )
        return response.content[0].text
    except Exception as e:
        logger.error("Response generation failed: %s", e)
        return (
            "Thank you for your inquiry. We have received your message and will "
            "be in touch shortly.\n\nThe Cayman Exclusive Charters Team"
        )
