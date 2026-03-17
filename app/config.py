"""
Centralised configuration and business constants for Cayman Exclusive Charters.

All time slots, pricing rules, and business constants live here so they can
be updated in a single place without touching logic files.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import List

from app.models import CharterSlot


# ---------------------------------------------------------------------------
# Application / Environment
# ---------------------------------------------------------------------------

TIMEZONE: str = "America/Cayman"
APP_NAME: str = "Cayman Exclusive Charters – Booking Assistant"
BRAND_SIGNATURE: str = "Captain Justin"
BUSINESS_NAME: str = "Cayman Exclusive Charters"

# Google OAuth / Service Account
GOOGLE_CREDENTIALS_JSON: str = os.environ.get("GOOGLE_CREDENTIALS_JSON", "")
GOOGLE_CALENDAR_ID: str = os.environ.get("GOOGLE_CALENDAR_ID", "primary")

# Gmail sender address (must match the authenticated Google account)
GMAIL_SENDER: str = os.environ.get("GMAIL_SENDER", "")

# Webhook security token (optional — validated if set)
WEBHOOK_SECRET: str = os.environ.get("WEBHOOK_SECRET", "")

# How far ahead to search for next available date (days)
MAX_FORWARD_SEARCH_DAYS: int = 30


# ---------------------------------------------------------------------------
# Charter Time Slots
# ---------------------------------------------------------------------------

CHARTER_SLOTS: List[CharterSlot] = [
    CharterSlot(
        label="Morning Charter (9:00 AM – 1:00 PM)",
        start_hour=9,
        start_minute=0,
        end_hour=13,
        end_minute=0,
        duration_hours=4.0,
    ),
    CharterSlot(
        label="Afternoon Charter (2:00 PM – 6:00 PM)",
        start_hour=14,
        start_minute=0,
        end_hour=18,
        end_minute=0,
        duration_hours=4.0,
    ),
    CharterSlot(
        label="Full-Day Charter (10:00 AM – 4:00 PM)",
        start_hour=10,
        start_minute=0,
        end_hour=16,
        end_minute=0,
        duration_hours=6.0,
    ),
    CharterSlot(
        label="Full-Day Charter (11:00 AM – 5:00 PM)",
        start_hour=11,
        start_minute=0,
        end_hour=17,
        end_minute=0,
        duration_hours=6.0,
    ),
    CharterSlot(
        label="Full-Day Charter (11:00 AM – 6:00 PM)",
        start_hour=11,
        start_minute=0,
        end_hour=18,
        end_minute=0,
        duration_hours=7.0,
    ),
]

# Quick lookup map: keyword → slot label fragment
SLOT_KEYWORD_MAP: dict[str, str] = {
    "morning": "Morning Charter",
    "afternoon": "Afternoon Charter",
    "full day": "Full-Day Charter",
    "full-day": "Full-Day Charter",
    "fullday": "Full-Day Charter",
    "all day": "Full-Day Charter",
}


# ---------------------------------------------------------------------------
# Pricing Constants
# ---------------------------------------------------------------------------

RATE_PER_HOUR: float = 700.0          # USD per hour
MINIMUM_HOURS: float = 4.0            # 4-hour minimum
SERVICE_CHARGE_RATE: float = 0.20     # 20% service charge
BASE_GUEST_LIMIT: int = 14            # included in base price
EXTRA_GUEST_FEE: float = 75.0         # per person above 14
MAX_GUESTS: int = 25
DEPOSIT_AMOUNT: float = 700.0         # USD


# ---------------------------------------------------------------------------
# Payment Options
# ---------------------------------------------------------------------------

PAYMENT_ZELLE: str = "7863890875"
PAYMENT_CASHAPP: str = "https://cash.app/$Caymanexclusive"
PAYMENT_WIRE: str = "Bank wire details available upon request"


# ---------------------------------------------------------------------------
# Concierge Commission Defaults
# ---------------------------------------------------------------------------

DEFAULT_COMMISSION_RATE: float = 0.10   # 10%
COMMISSION_REMINDER_DAYS: List[int] = [0, 3, 7]


# ---------------------------------------------------------------------------
# Charter Description (used verbatim in emails)
# ---------------------------------------------------------------------------

CHARTER_DESCRIPTION: str = """\
Your Private Charter Includes:

• Professional captain and two crew members dedicated to ensuring you and your \
guests have an extraordinary experience
• Use of our jet ski
• Underwater scooters
• Water, ice, soft drinks, and local beers
• Fresh fruit platter and light snacks
• Welcome drinks upon boarding
• Complimentary personalized welcome sign or a small custom message for your group
• Towels
• Optional décor packages for special occasions (additional cost)

You'll be cruising on our brand-new 2025 Leopard 46PC — a stunning catamaran \
designed for ultimate comfort and luxury on the water. She features 3 bathrooms, \
3 cabins, a spacious saloon, a front lounge area, a second-level flybridge with \
seating and a daybed, and an aft cockpit dining table perfect for enjoying drinks \
or snacks together.\
"""


# ---------------------------------------------------------------------------
# Keywords for Intent Detection
# ---------------------------------------------------------------------------

PRICING_KEYWORDS: List[str] = [
    "price", "pricing", "cost", "rate", "rates", "quote", "how much",
    "what does it cost", "fee", "fees", "charge",
]

BOOKING_KEYWORDS: List[str] = [
    "book", "booking", "reserve", "reservation", "confirm", "confirmation",
    "secure", "move forward", "ready to go", "let's do it", "proceed",
    "put it down", "hold the date", "deposit",
]
