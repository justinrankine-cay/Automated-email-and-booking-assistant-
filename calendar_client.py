import logging
from datetime import datetime, timedelta
from googleapiclient.discovery import build
from config import get_google_credentials, CALENDAR_ID, CALENDAR_DELEGATE_EMAIL

logger = logging.getLogger(__name__)

# Cayman Islands timezone
_TZ = "America/Cayman"


def _service():
    # Use domain-wide delegation when the calendar is 'primary' (belongs to a user,
    # not the service account itself).
    subject = CALENDAR_DELEGATE_EMAIL if CALENDAR_ID == "primary" else None
    creds = get_google_credentials(subject=subject)
    return build("calendar", "v3", credentials=creds)


def check_availability(date_str: str, duration_hours: float = 4) -> dict:
    """Return booked slots for date_str (YYYY-MM-DD)."""
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d")
        time_min = date.isoformat() + "Z"
        time_max = (date + timedelta(days=1)).isoformat() + "Z"

        result = (
            _service()
            .events()
            .list(
                calendarId=CALENDAR_ID,
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )

        events = result.get("items", [])
        return {
            "date": date_str,
            "is_busy": len(events) > 0,
            "booked_slots": [
                {
                    "summary": e.get("summary", "Booking"),
                    "start": e["start"].get("dateTime", e["start"].get("date")),
                    "end": e["end"].get("dateTime", e["end"].get("date")),
                }
                for e in events
            ],
        }
    except Exception as e:
        logger.error("Calendar availability check failed: %s", e)
        return {"date": date_str, "error": str(e), "is_busy": None}


def create_booking(
    summary: str,
    date_str: str,
    start_time: str,
    duration_hours: float,
    description: str = "",
    attendee_email: str = None,
) -> dict:
    """Create a calendar event. start_time format: HH:MM (24-hour)."""
    try:
        start_dt = datetime.strptime(f"{date_str} {start_time}", "%Y-%m-%d %H:%M")
        end_dt = start_dt + timedelta(hours=duration_hours)

        event = {
            "summary": summary,
            "description": description,
            "start": {"dateTime": start_dt.isoformat(), "timeZone": _TZ},
            "end": {"dateTime": end_dt.isoformat(), "timeZone": _TZ},
        }
        if attendee_email:
            event["attendees"] = [{"email": attendee_email}]

        created = (
            _service()
            .events()
            .insert(calendarId=CALENDAR_ID, body=event, sendUpdates="all")
            .execute()
        )
        logger.info("Booking created: %s", created.get("id"))
        return {
            "success": True,
            "event_id": created.get("id"),
            "link": created.get("htmlLink"),
        }
    except Exception as e:
        logger.error("Failed to create booking: %s", e)
        return {"success": False, "error": str(e)}
