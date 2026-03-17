"""
Natural language parsers for inbound charter inquiry emails.

Handles:
  - Date extraction (relative and absolute expressions)
  - Time-of-day / slot preference extraction
  - Guest count extraction
  - Intent classification (availability / pricing / booking)
"""
from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional
from zoneinfo import ZoneInfo

from app.config import (
    BOOKING_KEYWORDS,
    PRICING_KEYWORDS,
    SLOT_KEYWORD_MAP,
    TIMEZONE,
)
from app.models import ResponseType
from app.utils import StructuredLogger

log = StructuredLogger("parsers")

CAYMAN_TZ = ZoneInfo(TIMEZONE)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _today_cayman() -> date:
    """Return today's date in the America/Cayman timezone."""
    from datetime import datetime
    return datetime.now(CAYMAN_TZ).date()


# Month name → number map (English)
_MONTH_MAP: dict[str, int] = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}

_WEEKDAY_MAP: dict[str, int] = {
    "monday": 0, "mon": 0,
    "tuesday": 1, "tue": 1, "tues": 1,
    "wednesday": 2, "wed": 2,
    "thursday": 3, "thu": 3, "thur": 3, "thurs": 3,
    "friday": 4, "fri": 4,
    "saturday": 5, "sat": 5,
    "sunday": 6, "sun": 6,
}


def _next_weekday(weekday: int, today: date, next_week: bool = False) -> date:
    """
    Return the next occurrence of ``weekday`` (0=Mon … 6=Sun).
    If ``next_week`` is True always skip past the coming occurrence.
    """
    days_ahead = weekday - today.weekday()
    if days_ahead <= 0 or next_week:
        days_ahead += 7
    return today + timedelta(days=days_ahead)


def _this_weekday(weekday: int, today: date) -> date:
    """
    Return the date of 'this <weekday>'.
    If the weekday is today or later this week, return it; otherwise next week.
    """
    days_ahead = weekday - today.weekday()
    if days_ahead < 0:
        days_ahead += 7
    return today + timedelta(days=days_ahead)


# ---------------------------------------------------------------------------
# Date Parser
# ---------------------------------------------------------------------------

def parse_date(text: str) -> Optional[date]:
    """
    Extract the first recognisable date from ``text``.

    Handles:
      - "March 18", "March 18th"
      - "3/18", "3/18/2026", "03/18/26"
      - "tomorrow"
      - "next Friday", "next Monday morning"
      - "this Sunday", "this Sunday afternoon"

    Returns None if no date can be confidently detected.
    """
    today = _today_cayman()
    text_lower = text.lower()

    # ---- Relative: tomorrow ------------------------------------------------
    if re.search(r"\btomorrow\b", text_lower):
        log.debug("date_parsed", method="relative", value="tomorrow")
        return today + timedelta(days=1)

    # ---- Relative: today ---------------------------------------------------
    if re.search(r"\btoday\b", text_lower):
        log.debug("date_parsed", method="relative", value="today")
        return today

    # ---- Relative: this <weekday> ------------------------------------------
    this_match = re.search(
        r"\bthis\s+(" + "|".join(_WEEKDAY_MAP.keys()) + r")\b",
        text_lower,
    )
    if this_match:
        wd = _WEEKDAY_MAP[this_match.group(1)]
        result = _this_weekday(wd, today)
        log.debug("date_parsed", method="this_weekday", value=str(result))
        return result

    # ---- Relative: next <weekday> ------------------------------------------
    next_match = re.search(
        r"\bnext\s+(" + "|".join(_WEEKDAY_MAP.keys()) + r")\b",
        text_lower,
    )
    if next_match:
        wd = _WEEKDAY_MAP[next_match.group(1)]
        result = _next_weekday(wd, today, next_week=True)
        log.debug("date_parsed", method="next_weekday", value=str(result))
        return result

    # ---- Absolute: Month Day [Year] ----------------------------------------
    # e.g. "March 18", "March 18th", "Mar 18 2026"
    month_pattern = "|".join(_MONTH_MAP.keys())
    abs_match = re.search(
        rf"\b({month_pattern})\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:[\s,]+(\d{{4}}))?\b",
        text_lower,
    )
    if abs_match:
        month_str, day_str, year_str = abs_match.groups()
        month = _MONTH_MAP[month_str]
        day = int(day_str)
        year = int(year_str) if year_str else today.year
        try:
            result = date(year, month, day)
            # If the parsed date has already passed this year, try next year
            if result < today and not year_str:
                result = date(year + 1, month, day)
            log.debug("date_parsed", method="month_name", value=str(result))
            return result
        except ValueError:
            pass

    # ---- Absolute: MM/DD[/YYYY or /YY] ------------------------------------
    numeric_match = re.search(
        r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b",
        text,
    )
    if numeric_match:
        m, d, y = numeric_match.groups()
        month, day = int(m), int(d)
        if 1 <= month <= 12 and 1 <= day <= 31:
            if y:
                year = int(y)
                if year < 100:
                    year += 2000
            else:
                year = today.year
            try:
                result = date(year, month, day)
                if result < today and not y:
                    result = date(year + 1, month, day)
                log.debug("date_parsed", method="numeric", value=str(result))
                return result
            except ValueError:
                pass

    log.debug("date_parsed", method="none", value=None)
    return None


# ---------------------------------------------------------------------------
# Slot Preference Parser
# ---------------------------------------------------------------------------

def parse_slot_preference(text: str) -> Optional[str]:
    """
    Detect whether the guest prefers morning, afternoon, or full-day.

    Returns a keyword string like 'morning', 'afternoon', or 'full day',
    or None if no preference is mentioned.
    """
    text_lower = text.lower()
    for keyword in SLOT_KEYWORD_MAP:
        if keyword in text_lower:
            return keyword
    return None


# ---------------------------------------------------------------------------
# Guest Count Parser
# ---------------------------------------------------------------------------

_WORD_TO_NUM: dict[str, int] = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20,
}

_GUEST_PATTERNS: list[tuple[str, int]] = [
    # "10 guests" / "10 people" / "10 adults"
    (r"(\d+)\s+(?:guests?|people|persons?|adults?|pax|passengers?)", 1),
    # "party of 12"
    (r"party\s+of\s+(\d+)", 1),
    # "group of 6"
    (r"group\s+of\s+(\d+)", 1),
    # "for 8"
    (r"\bfor\s+(\d+)\b", 1),
    # "us 10" / "there are 10 of us"
    (r"(\d+)\s+of\s+us", 1),
    # word-based: "twelve guests"
    (r"(" + "|".join(_WORD_TO_NUM.keys()) + r")\s+(?:guests?|people|persons?|adults?)", 0),
]


def parse_guest_count(text: str) -> Optional[int]:
    """
    Extract guest count from free-text email content.

    Returns an integer count or None if not found.
    """
    text_lower = text.lower()
    for pattern, group_idx in _GUEST_PATTERNS:
        match = re.search(pattern, text_lower)
        if match:
            raw = match.group(group_idx + 1) if group_idx == 0 else match.group(1)
            if raw.isdigit():
                count = int(raw)
            else:
                count = _WORD_TO_NUM.get(raw, 0)
            if 1 <= count <= 100:
                log.debug("guest_count_parsed", count=count, pattern=pattern)
                return count
    return None


# ---------------------------------------------------------------------------
# Intent Classifier
# ---------------------------------------------------------------------------

def classify_intent(subject: str, body: str) -> ResponseType:
    """
    Classify the guest's intent from subject + body text.

    Priority: booking intent > pricing inquiry > availability
    """
    combined = f"{subject} {body}".lower()

    for kw in BOOKING_KEYWORDS:
        if kw in combined:
            log.debug("intent_classified", result="booking_intent", keyword=kw)
            return ResponseType.BOOKING_INTENT

    for kw in PRICING_KEYWORDS:
        if kw in combined:
            log.debug("intent_classified", result="pricing", keyword=kw)
            return ResponseType.PRICING

    log.debug("intent_classified", result="availability")
    return ResponseType.AVAILABILITY
