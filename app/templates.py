"""
Premium email templates for Cayman Exclusive Charters.

All templates return (subject: str, body: str) tuples.
The tone is polished, warm, and luxury-oriented — representing the
Cayman Exclusive Charters brand.
"""
from __future__ import annotations

from datetime import date
from typing import Optional

from app.config import (
    BRAND_SIGNATURE,
    BUSINESS_NAME,
    CHARTER_DESCRIPTION,
    DEPOSIT_AMOUNT,
    PAYMENT_CASHAPP,
    PAYMENT_WIRE,
    PAYMENT_ZELLE,
)
from app.models import AvailabilityResult, CharterSlot, PricingQuote
from app.pricing import format_quote_block, format_standard_pricing_block
from app.utils import format_currency, format_date_long


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _greeting(first_name: Optional[str]) -> str:
    if first_name:
        return f"Hi {first_name},"
    return "Hello,"


def _slot_list(slots: list[CharterSlot]) -> str:
    """Return a bulleted list of slot labels."""
    return "\n".join(f"  • {s.label}" for s in slots)


def _signature() -> str:
    return (
        f"\nWarm regards,\n"
        f"{BRAND_SIGNATURE}\n"
        f"{BUSINESS_NAME}\n"
        f"📍 Grand Cayman | 🌊 caymancharters.com"
    )


def _payment_block() -> str:
    return (
        f"To secure your date we require a {format_currency(DEPOSIT_AMOUNT)} deposit, "
        f"payable via:\n\n"
        f"  • Zelle:    {PAYMENT_ZELLE}\n"
        f"  • Cash App: {PAYMENT_CASHAPP}\n"
        f"  • Wire:     {PAYMENT_WIRE}\n\n"
        f"Once your deposit is received, your charter is officially confirmed and we'll "
        f"send over your booking details."
    )


# ---------------------------------------------------------------------------
# 1. Availability Reply (date available)
# ---------------------------------------------------------------------------

def availability_email(
    first_name: Optional[str],
    availability: AvailabilityResult,
) -> tuple[str, str]:
    """
    Reply when at least one slot is available on the requested date.
    """
    date_str = format_date_long(availability.requested_date)
    slots_str = _slot_list(availability.available_slots)

    subject = f"Re: Charter Availability – {date_str}"

    body = f"""{_greeting(first_name)}

Thank you so much for reaching out to {BUSINESS_NAME} — we'd love to have you aboard!

Great news: **{date_str}** is available for a private charter. Here are the time slots open on that date:

{slots_str}

─────────────────────────────────────────────────────
{CHARTER_DESCRIPTION}
─────────────────────────────────────────────────────

To check pricing or reserve your date, simply reply with your preferred time slot and the number of guests in your party, and I'll send over a personalised quote and deposit details right away.

We look forward to creating an unforgettable experience for you and your guests on the crystal-clear waters of the Cayman Islands.
{_signature()}
"""
    return subject, body


# ---------------------------------------------------------------------------
# 2. Fully Booked – Next Available Date
# ---------------------------------------------------------------------------

def fully_booked_email(
    first_name: Optional[str],
    availability: AvailabilityResult,
) -> tuple[str, str]:
    """
    Reply when the requested date is fully booked and a next available date
    has been found.
    """
    requested_str = format_date_long(availability.requested_date)

    subject = f"Re: Charter Availability – {requested_str}"

    if availability.next_available_date:
        next_str = format_date_long(availability.next_available_date)
        next_slots_str = _slot_list(availability.next_available_slots)

        body = f"""{_greeting(first_name)}

Thank you for your interest in {BUSINESS_NAME}!

Unfortunately, **{requested_str}** is fully booked. The good news — we have availability just around the corner.

The next available date is **{next_str}**, with the following time slots open:

{next_slots_str}

─────────────────────────────────────────────────────
{CHARTER_DESCRIPTION}
─────────────────────────────────────────────────────

If {next_str} works for you, reply with your preferred slot and guest count and I'll send over your personalised quote and deposit information to lock it in.

We'd love to make this an experience you'll never forget.
{_signature()}
"""
    else:
        body = f"""{_greeting(first_name)}

Thank you for reaching out to {BUSINESS_NAME}!

Unfortunately, **{requested_str}** is fully booked, and our calendar appears to be quite full for the coming weeks. Please reply with a range of dates that work for you and we'll find the perfect time to get you out on the water.
{_signature()}
"""
    return subject, body


# ---------------------------------------------------------------------------
# 3. Pricing Reply (with availability)
# ---------------------------------------------------------------------------

def pricing_email(
    first_name: Optional[str],
    availability: AvailabilityResult,
    quote: Optional[PricingQuote] = None,
    slot: Optional[CharterSlot] = None,
    guest_count: Optional[int] = None,
) -> tuple[str, str]:
    """
    Reply with pricing information, optionally including a personalised quote.
    Includes available slots for the requested date.
    """
    date_str = format_date_long(availability.requested_date)
    subject = f"Re: Charter Pricing – {date_str}"

    if availability.is_available:
        slots_section = (
            f"And the good news — **{date_str}** is available! "
            f"Here are your open time slots:\n\n"
            f"{_slot_list(availability.available_slots)}"
        )
    elif availability.next_available_date:
        next_str = format_date_long(availability.next_available_date)
        slots_section = (
            f"Please note that **{date_str}** is fully booked. "
            f"The next available date is **{next_str}**, with these slots open:\n\n"
            f"{_slot_list(availability.next_available_slots)}"
        )
    else:
        slots_section = (
            f"Unfortunately **{date_str}** is fully booked. "
            f"Please reply with alternative dates and we'll find the perfect time for you."
        )

    if quote and slot:
        pricing_section = (
            f"Based on your group of **{guest_count} guests** and the "
            f"**{slot.label}**, here is your personalised quote:\n\n"
            f"{format_quote_block(quote, slot)}"
        )
    else:
        pricing_section = (
            f"Here is our pricing at a glance:\n\n"
            f"{format_standard_pricing_block()}\n\n"
            f"Just reply with your preferred time slot and guest count and "
            f"I'll send you an exact quote within minutes."
        )

    body = f"""{_greeting(first_name)}

Thank you for your interest in {BUSINESS_NAME} — you've chosen a wonderful way to experience Grand Cayman!

{slots_section}

─────────────────────────────────────────────────────
PRICING
─────────────────────────────────────────────────────

{pricing_section}

─────────────────────────────────────────────────────
{CHARTER_DESCRIPTION}
─────────────────────────────────────────────────────

Ready to move forward? {_payment_block()}

We would love to welcome you aboard and make this a truly exceptional day on the water.
{_signature()}
"""
    return subject, body


# ---------------------------------------------------------------------------
# 4. Booking Intent / Deposit Request
# ---------------------------------------------------------------------------

def booking_intent_email(
    first_name: Optional[str],
    availability: AvailabilityResult,
    preferred_slot: Optional[CharterSlot] = None,
    quote: Optional[PricingQuote] = None,
    guest_count: Optional[int] = None,
) -> tuple[str, str]:
    """
    Reply for guests who are ready to book.
    Sends deposit instructions and confirms availability.
    """
    date_str = format_date_long(availability.requested_date)
    subject = f"Re: Charter Booking – {date_str}"

    if availability.is_available:
        if preferred_slot:
            slot_line = (
                f"Your selected time slot — **{preferred_slot.label}** on "
                f"**{date_str}** — is available and ready to be confirmed."
            )
        else:
            slot_line = (
                f"**{date_str}** is available! Here are the open slots:\n\n"
                f"{_slot_list(availability.available_slots)}\n\n"
                f"Just let me know which slot you'd like to reserve."
            )
    elif availability.next_available_date:
        next_str = format_date_long(availability.next_available_date)
        slot_line = (
            f"Unfortunately **{date_str}** is fully booked. The next available "
            f"date is **{next_str}**, with these slots open:\n\n"
            f"{_slot_list(availability.next_available_slots)}\n\n"
            f"If you'd like to reserve one of these, I can hold it for you as "
            f"soon as your deposit is received."
        )
    else:
        slot_line = (
            f"Unfortunately **{date_str}** is fully booked. Please reply "
            f"with a few alternative dates and we'll get you sorted."
        )

    if quote and preferred_slot:
        quote_section = (
            f"\n─────────────────────────────────────────────────────\n"
            f"YOUR QUOTE\n"
            f"─────────────────────────────────────────────────────\n\n"
            f"{format_quote_block(quote, preferred_slot)}\n"
        )
    else:
        quote_section = ""

    body = f"""{_greeting(first_name)}

We are so excited to host you aboard {BUSINESS_NAME}!

{slot_line}
{quote_section}
─────────────────────────────────────────────────────
HOW TO CONFIRM YOUR BOOKING
─────────────────────────────────────────────────────

{_payment_block()}

Please include your name and charter date in the payment note so we can match your deposit right away.

─────────────────────────────────────────────────────
{CHARTER_DESCRIPTION}
─────────────────────────────────────────────────────

If you have any questions before sending your deposit, don't hesitate to reach out — we're here to help every step of the way.

We can't wait to welcome you aboard!
{_signature()}
"""
    return subject, body


# ---------------------------------------------------------------------------
# 5. Clarification Email (no date found)
# ---------------------------------------------------------------------------

def clarification_email(first_name: Optional[str]) -> tuple[str, str]:
    """
    Reply asking the guest to provide their preferred charter date.
    """
    subject = "Re: Your Charter Inquiry – Cayman Exclusive Charters"

    body = f"""{_greeting(first_name)}

Thank you for reaching out to {BUSINESS_NAME} — we're thrilled you're considering us for your experience on the water!

To help me check availability and provide you with the best options, could you share a few details?

  • What date (or dates) are you considering for your charter?
  • What time of day works best — **Morning** (9 AM – 1 PM), **Afternoon** (2 PM – 6 PM), or a **Full-Day** option?
  • How many guests will be joining you?

As soon as I have those details, I'll check our calendar right away and get back to you with availability and pricing.

─────────────────────────────────────────────────────
{CHARTER_DESCRIPTION}
─────────────────────────────────────────────────────

We look forward to making your Cayman Islands experience truly unforgettable.
{_signature()}
"""
    return subject, body


# ---------------------------------------------------------------------------
# 6. Commission Emails (internal + concierge)
# ---------------------------------------------------------------------------

def concierge_commission_confirmation_email(
    concierge_name: str,
    concierge_email: str,
    guest_name: str,
    charter_date: date,
    commission_amount: float,
    commission_rate: float,
    charter_total: float,
) -> tuple[str, str]:
    """
    Email sent to the concierge confirming their commission on a booking.
    """
    subject = (
        f"{BUSINESS_NAME} – Commission Confirmation for "
        f"{guest_name} | {format_date_long(charter_date)}"
    )
    body = f"""Hi {concierge_name},

Thank you for referring {guest_name} to {BUSINESS_NAME}! We truly appreciate your partnership.

Here are the details of your commission for this booking:

  Charter Date:      {format_date_long(charter_date)}
  Guest:             {guest_name}
  Charter Total:     {format_currency(charter_total)}
  Commission Rate:   {int(commission_rate * 100)}%
  Commission Amount: {format_currency(commission_amount)}

Your commission will be processed and paid following the completion of the charter. If you have any questions, please don't hesitate to reach out.

Thank you again — we look forward to continuing to work with you!
{_signature()}
"""
    return subject, body


def internal_commission_reminder_email(
    concierge_name: str,
    concierge_email: str,
    guest_name: str,
    charter_date: date,
    commission_amount: float,
    reminder_day: int,
) -> tuple[str, str]:
    """
    Internal reminder email for unpaid concierge commissions.
    """
    day_label = {0: "Same Day", 3: "3-Day", 7: "7-Day"}.get(reminder_day, f"Day-{reminder_day}")
    subject = (
        f"[ACTION REQUIRED] {day_label} Commission Reminder – "
        f"{concierge_name} | {guest_name}"
    )
    body = f"""Internal Commission Reminder — {day_label}

This is an automated reminder that a concierge commission has NOT yet been paid.

  Concierge:         {concierge_name} ({concierge_email})
  Guest:             {guest_name}
  Charter Date:      {format_date_long(charter_date)}
  Commission Owed:   {format_currency(commission_amount)}

Please process this commission payment and mark it as paid in the system.

— {BUSINESS_NAME} Booking Automation
"""
    return subject, body
