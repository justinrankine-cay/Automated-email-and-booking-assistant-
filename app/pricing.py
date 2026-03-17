"""
Pricing calculation logic for Cayman Exclusive Charters.

All business rules are sourced from app/config.py so they can be updated
in one place.
"""
from __future__ import annotations

from typing import Optional

from app.config import (
    BASE_GUEST_LIMIT,
    DEPOSIT_AMOUNT,
    EXTRA_GUEST_FEE,
    MAX_GUESTS,
    MINIMUM_HOURS,
    RATE_PER_HOUR,
    SERVICE_CHARGE_RATE,
)
from app.models import CharterSlot, PricingQuote
from app.utils import StructuredLogger, format_currency

log = StructuredLogger("pricing")


# ---------------------------------------------------------------------------
# Core calculation
# ---------------------------------------------------------------------------

def calculate_quote(
    slot: CharterSlot,
    guest_count: Optional[int] = None,
) -> PricingQuote:
    """
    Calculate a full pricing quote for a given slot and optional guest count.

    Args:
        slot:        The CharterSlot selected by the guest.
        guest_count: Number of guests. Defaults to BASE_GUEST_LIMIT if None.

    Returns:
        A PricingQuote with a complete cost breakdown.

    Raises:
        ValueError: If guest_count exceeds MAX_GUESTS.
    """
    duration_hours = max(slot.duration_hours, MINIMUM_HOURS)
    count = guest_count if guest_count is not None else BASE_GUEST_LIMIT

    if count > MAX_GUESTS:
        raise ValueError(
            f"Guest count {count} exceeds the maximum allowed ({MAX_GUESTS})."
        )

    base_total = RATE_PER_HOUR * duration_hours
    extra_guests = max(0, count - BASE_GUEST_LIMIT)
    extra_guest_fee = extra_guests * EXTRA_GUEST_FEE
    subtotal = base_total + extra_guest_fee
    service_charge = subtotal * SERVICE_CHARGE_RATE
    total = subtotal + service_charge

    quote = PricingQuote(
        duration_hours=duration_hours,
        guest_count=count,
        base_rate_per_hour=RATE_PER_HOUR,
        base_total=base_total,
        extra_guests=extra_guests,
        extra_guest_fee=extra_guest_fee,
        subtotal=subtotal,
        service_charge_rate=SERVICE_CHARGE_RATE,
        service_charge=service_charge,
        total=total,
        deposit_amount=DEPOSIT_AMOUNT,
    )

    log.info(
        "quote_calculated",
        slot=slot.label,
        guest_count=count,
        total=total,
        deposit=DEPOSIT_AMOUNT,
    )
    return quote


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def format_quote_block(quote: PricingQuote, slot: CharterSlot) -> str:
    """
    Return a multi-line plain-text pricing breakdown suitable for email body.
    """
    lines = [
        f"Charter Duration: {quote.duration_hours:.0f} hours",
        f"Guests: {quote.guest_count}",
        "",
        f"Base Rate:        {format_currency(quote.base_rate_per_hour)}/hr × {quote.duration_hours:.0f} hrs = {format_currency(quote.base_total)}",
    ]
    if quote.extra_guests > 0:
        lines.append(
            f"Extra Guests:     {quote.extra_guests} × {format_currency(EXTRA_GUEST_FEE)} = {format_currency(quote.extra_guest_fee)}"
        )
    lines += [
        f"Subtotal:         {format_currency(quote.subtotal)}",
        f"Service Charge:   20% = {format_currency(quote.service_charge)}",
        "─" * 40,
        f"TOTAL:            {format_currency(quote.total)}",
        f"Deposit Required: {format_currency(quote.deposit_amount)} (to confirm your booking)",
    ]
    return "\n".join(lines)


def format_standard_pricing_block() -> str:
    """
    Return a plain-text pricing reference block when guest count is unknown.
    """
    return (
        f"• {format_currency(RATE_PER_HOUR)} per hour (4-hour minimum)\n"
        f"• Pricing includes up to {BASE_GUEST_LIMIT} guests\n"
        f"• Additional guests: {format_currency(EXTRA_GUEST_FEE)} per person "
        f"(up to {MAX_GUESTS} guests total)\n"
        f"• 20% service charge applies\n"
        f"• All prices in USD\n"
        f"• Deposit to confirm: {format_currency(DEPOSIT_AMOUNT)}"
    )
