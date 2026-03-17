"""
Charter slot availability engine.

Determines which time slots are free on a requested date by comparing
charter slot windows against existing Google Calendar events.

Rules:
  - All Google Calendar events are considered existing charters.
  - A slot is available only if NO calendar event overlaps with it.
  - If the requested date is fully booked, search forward up to
    MAX_FORWARD_SEARCH_DAYS to find the next available date.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from app.calendar_service import (
    get_events_for_date,
    get_events_for_date_range,
    parse_event_time_range,
)
from app.config import CHARTER_SLOTS, MAX_FORWARD_SEARCH_DAYS, TIMEZONE
from app.models import AvailabilityResult, CharterSlot
from app.utils import StructuredLogger, format_date_long

log = StructuredLogger("availability")
CAYMAN_TZ = ZoneInfo(TIMEZONE)


# ---------------------------------------------------------------------------
# Overlap detection
# ---------------------------------------------------------------------------

def _slot_datetime(target_date: date, hour: int, minute: int) -> datetime:
    """Return a timezone-aware datetime for a slot boundary on target_date."""
    return datetime(
        target_date.year,
        target_date.month,
        target_date.day,
        hour,
        minute,
        0,
        tzinfo=CAYMAN_TZ,
    )


def _slot_overlaps_event(
    slot: CharterSlot,
    target_date: date,
    event: dict[str, Any],
) -> bool:
    """
    Return True if a charter slot overlaps with a calendar event.

    Overlap condition:  slot_start < event_end  AND  slot_end > event_start

    All-day events are treated as blocking the entire day (both slot start and
    end fall within the blocked range).
    """
    start_raw = event.get("start", {})
    end_raw = event.get("end", {})

    slot_start = _slot_datetime(target_date, slot.start_hour, slot.start_minute)
    slot_end = _slot_datetime(target_date, slot.end_hour, slot.end_minute)

    # All-day event — blocks everything on that date
    if "date" in start_raw and "dateTime" not in start_raw:
        return True

    event_start, event_end = parse_event_time_range(event)
    if event_start is None or event_end is None:
        return False

    return slot_start < event_end and slot_end > event_start


# ---------------------------------------------------------------------------
# Single-date availability
# ---------------------------------------------------------------------------

def get_available_slots(
    target_date: date,
    events: list[dict[str, Any]] | None = None,
) -> list[CharterSlot]:
    """
    Return all charter slots that are free on ``target_date``.

    Args:
        target_date: Date to check.
        events:      Pre-fetched calendar events (avoids an extra API call when
                     doing a range search).  If None, events are fetched fresh.
    """
    if events is None:
        events = get_events_for_date(target_date)

    available = []
    for slot in CHARTER_SLOTS:
        blocked = any(
            _slot_overlaps_event(slot, target_date, event) for event in events
        )
        if not blocked:
            available.append(slot)
            log.debug(
                "slot_available",
                date=str(target_date),
                slot=slot.label,
            )
        else:
            log.debug(
                "slot_blocked",
                date=str(target_date),
                slot=slot.label,
            )

    return available


# ---------------------------------------------------------------------------
# Forward search for next available date
# ---------------------------------------------------------------------------

def find_next_available_date(
    start_date: date,
) -> tuple[date | None, list[CharterSlot]]:
    """
    Search forward from ``start_date`` (exclusive) for the next date that has
    at least one available charter slot.

    Searches up to MAX_FORWARD_SEARCH_DAYS days ahead using a single batched
    API call for efficiency.

    Returns:
        (next_date, available_slots) or (None, []) if none found.
    """
    search_start = start_date + timedelta(days=1)
    search_end = start_date + timedelta(days=MAX_FORWARD_SEARCH_DAYS)

    log.info(
        "searching_next_available",
        from_date=str(search_start),
        to_date=str(search_end),
    )

    events_by_date = get_events_for_date_range(search_start, search_end)

    cursor = search_start
    while cursor <= search_end:
        day_events = events_by_date.get(cursor, [])
        slots = get_available_slots(cursor, events=day_events)
        if slots:
            log.info(
                "next_available_date_found",
                date=str(cursor),
                slot_count=len(slots),
            )
            return cursor, slots
        cursor += timedelta(days=1)

    log.info("no_available_date_found", days_searched=MAX_FORWARD_SEARCH_DAYS)
    return None, []


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def check_availability(target_date: date) -> AvailabilityResult:
    """
    Full availability check for ``target_date``.

    - Fetches calendar events for that date.
    - Determines which slots are free.
    - If none are free, searches forward for the next available date.

    Returns:
        AvailabilityResult with all relevant data populated.
    """
    log.info("checking_availability", date=str(target_date))

    events = get_events_for_date(target_date)
    available_slots = get_available_slots(target_date, events=events)
    is_available = len(available_slots) > 0

    log.info(
        "availability_result",
        date=str(target_date),
        is_available=is_available,
        available_slots=[s.label for s in available_slots],
    )

    result = AvailabilityResult(
        requested_date=target_date,
        available_slots=available_slots,
        is_available=is_available,
    )

    if not is_available:
        next_date, next_slots = find_next_available_date(target_date)
        result.next_available_date = next_date
        result.next_available_slots = next_slots

        if next_date:
            log.info(
                "next_available_date",
                requested=str(target_date),
                next=str(next_date),
                slots=[s.label for s in next_slots],
            )
        else:
            log.warning(
                "no_availability_found",
                requested=str(target_date),
                days_searched=MAX_FORWARD_SEARCH_DAYS,
            )

    return result
