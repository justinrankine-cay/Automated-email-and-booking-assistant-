"""
Google Calendar API service layer.

Authenticates using a service-account JSON stored in the GOOGLE_CREDENTIALS_JSON
environment variable (base-64 encoded or raw JSON string).  Fetches all calendar
events for a given date range and exposes them as plain Python dicts so the rest
of the app stays decoupled from the Google API client library.
"""
from __future__ import annotations

import base64
import json
import os
from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.config import GOOGLE_CALENDAR_ID, GOOGLE_CREDENTIALS_JSON, TIMEZONE
from app.utils import StructuredLogger

log = StructuredLogger("calendar_service")

CAYMAN_TZ = ZoneInfo(TIMEZONE)
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


# ---------------------------------------------------------------------------
# Credential loading
# ---------------------------------------------------------------------------

def _load_credentials() -> service_account.Credentials:
    """
    Load Google service-account credentials from the environment variable
    GOOGLE_CREDENTIALS_JSON.

    The value may be:
      - A raw JSON string (the contents of the service-account key file)
      - A base-64-encoded version of that JSON string

    Raises:
        EnvironmentError: If the environment variable is missing or invalid.
    """
    raw = GOOGLE_CREDENTIALS_JSON.strip()
    if not raw:
        raise EnvironmentError(
            "GOOGLE_CREDENTIALS_JSON environment variable is not set. "
            "Please provide a service-account JSON key."
        )

    # Try to decode as base-64 first; fall through if it is plain JSON
    try:
        decoded = base64.b64decode(raw).decode("utf-8")
        info = json.loads(decoded)
    except Exception:
        try:
            info = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise EnvironmentError(
                "GOOGLE_CREDENTIALS_JSON is not valid JSON or base-64-encoded JSON."
            ) from exc

    credentials = service_account.Credentials.from_service_account_info(
        info, scopes=SCOPES
    )
    return credentials


def _build_service():
    """Return an authenticated Google Calendar API service object."""
    credentials = _load_credentials()
    service = build("calendar", "v3", credentials=credentials, cache_discovery=False)
    log.debug("calendar_service_built")
    return service


# ---------------------------------------------------------------------------
# Event fetching
# ---------------------------------------------------------------------------

def get_events_for_date(target_date: date) -> list[dict[str, Any]]:
    """
    Fetch all Google Calendar events that occur on ``target_date``.

    Uses the America/Cayman timezone for the day boundaries.

    Args:
        target_date: The date to query.

    Returns:
        List of event resource dicts from the Google Calendar API.

    Raises:
        HttpError: On Google API failures.
        EnvironmentError: If credentials cannot be loaded.
    """
    # Day boundaries in Cayman time, converted to UTC ISO-8601 for the API
    start_of_day = datetime(
        target_date.year, target_date.month, target_date.day,
        0, 0, 0, tzinfo=CAYMAN_TZ
    )
    end_of_day = start_of_day + timedelta(days=1)

    time_min = start_of_day.isoformat()
    time_max = end_of_day.isoformat()

    log.info(
        "fetching_calendar_events",
        date=str(target_date),
        time_min=time_min,
        time_max=time_max,
        calendar_id=GOOGLE_CALENDAR_ID,
    )

    try:
        service = _build_service()
        result = (
            service.events()
            .list(
                calendarId=GOOGLE_CALENDAR_ID,
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        events = result.get("items", [])
        log.info("calendar_events_fetched", date=str(target_date), count=len(events))
        return events

    except HttpError as exc:
        log.error(
            "calendar_api_error",
            date=str(target_date),
            status=exc.status_code,
            error=str(exc),
        )
        raise


def get_events_for_date_range(
    start_date: date,
    end_date: date,
) -> dict[date, list[dict[str, Any]]]:
    """
    Batch-fetch events for every date in [start_date, end_date] with a single
    API call.  Returns a dict keyed by date.

    This is more efficient than calling get_events_for_date() in a loop when
    searching for the next available date.
    """
    start_dt = datetime(
        start_date.year, start_date.month, start_date.day, 0, 0, 0,
        tzinfo=CAYMAN_TZ,
    )
    end_dt = datetime(
        end_date.year, end_date.month, end_date.day, 23, 59, 59,
        tzinfo=CAYMAN_TZ,
    )

    log.info(
        "fetching_calendar_range",
        start=str(start_date),
        end=str(end_date),
        calendar_id=GOOGLE_CALENDAR_ID,
    )

    try:
        service = _build_service()
        result = (
            service.events()
            .list(
                calendarId=GOOGLE_CALENDAR_ID,
                timeMin=start_dt.isoformat(),
                timeMax=end_dt.isoformat(),
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        raw_events = result.get("items", [])
    except HttpError as exc:
        log.error(
            "calendar_range_api_error",
            start=str(start_date),
            end=str(end_date),
            status=exc.status_code,
            error=str(exc),
        )
        raise

    # Group events by date (Cayman timezone)
    events_by_date: dict[date, list[dict]] = {}
    cursor = start_date
    while cursor <= end_date:
        events_by_date[cursor] = []
        cursor += timedelta(days=1)

    for event in raw_events:
        event_date = _event_date(event)
        if event_date and event_date in events_by_date:
            events_by_date[event_date].append(event)

    log.info(
        "calendar_range_fetched",
        total_events=len(raw_events),
        days=len(events_by_date),
    )
    return events_by_date


# ---------------------------------------------------------------------------
# Event parsing helpers
# ---------------------------------------------------------------------------

def _event_date(event: dict[str, Any]) -> date | None:
    """Extract the local Cayman date from a calendar event resource."""
    start = event.get("start", {})
    # All-day events
    if "date" in start:
        return date.fromisoformat(start["date"])
    # Timed events
    if "dateTime" in start:
        dt = datetime.fromisoformat(start["dateTime"])
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=CAYMAN_TZ)
        return dt.astimezone(CAYMAN_TZ).date()
    return None


def parse_event_time_range(
    event: dict[str, Any],
) -> tuple[datetime | None, datetime | None]:
    """
    Return (start_datetime, end_datetime) in Cayman timezone for a timed event,
    or (None, None) for all-day events.
    """
    start_raw = event.get("start", {})
    end_raw = event.get("end", {})

    if "dateTime" not in start_raw:
        return None, None

    start_dt = datetime.fromisoformat(start_raw["dateTime"])
    end_dt = datetime.fromisoformat(end_raw.get("dateTime", start_raw["dateTime"]))

    if start_dt.tzinfo is None:
        start_dt = start_dt.replace(tzinfo=CAYMAN_TZ)
    if end_dt.tzinfo is None:
        end_dt = end_dt.replace(tzinfo=CAYMAN_TZ)

    return start_dt.astimezone(CAYMAN_TZ), end_dt.astimezone(CAYMAN_TZ)
