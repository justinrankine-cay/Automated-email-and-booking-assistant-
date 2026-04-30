import os
import json
import base64
from google.oauth2 import service_account

WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")
GMAIL_SENDER = os.environ.get("GMAIL_SENDER", "bookings@caymanexclusivecharters.com")
CALENDAR_ID = os.environ.get("GOOGLE_CALENDAR_ID", "primary")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
# For domain-wide delegation on a 'primary' calendar, the service account
# impersonates this address. Defaults to GMAIL_SENDER if not set separately.
CALENDAR_DELEGATE_EMAIL = os.environ.get("CALENDAR_DELEGATE_EMAIL", "") or GMAIL_SENDER

GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/calendar",
]


def get_google_credentials(subject: str = None):
    """Build Google service account credentials, optionally delegated to subject."""
    creds_b64 = os.environ.get("GOOGLE_CREDENTIALS_JSON", "")
    if not creds_b64:
        raise ValueError("GOOGLE_CREDENTIALS_JSON environment variable is not set")
    creds_json = base64.b64decode(creds_b64).decode("utf-8")
    creds_data = json.loads(creds_json)
    creds = service_account.Credentials.from_service_account_info(
        creds_data, scopes=GOOGLE_SCOPES
    )
    if subject:
        return creds.with_subject(subject)
    return creds
