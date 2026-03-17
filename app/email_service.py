"""
Gmail API service layer — sends outbound emails on behalf of the business.

Authentication uses the same service-account credentials as the Calendar
service.  The service account must have domain-wide delegation enabled and
be granted the Gmail send scope for the GMAIL_SENDER address.

Alternatively, you can authenticate with OAuth 2.0 user credentials by
swapping in a `google.oauth2.credentials.Credentials` object.
"""
from __future__ import annotations

import base64
import json
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.config import GMAIL_SENDER, GOOGLE_CREDENTIALS_JSON
from app.utils import StructuredLogger

log = StructuredLogger("email_service")

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
]


# ---------------------------------------------------------------------------
# Credential loading (delegated to sender address)
# ---------------------------------------------------------------------------

def _load_gmail_credentials() -> service_account.Credentials:
    """
    Load service-account credentials with domain-wide delegation scoped to
    send email as GMAIL_SENDER.

    The service account must have:
      1. Domain-Wide Delegation enabled in Google Workspace Admin.
      2. The Gmail API scopes authorised for the service account client ID.
    """
    raw = GOOGLE_CREDENTIALS_JSON.strip()
    if not raw:
        raise EnvironmentError(
            "GOOGLE_CREDENTIALS_JSON environment variable is not set."
        )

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

    if not GMAIL_SENDER:
        raise EnvironmentError(
            "GMAIL_SENDER environment variable is not set. "
            "Set it to the Gmail address that will send replies."
        )

    credentials = service_account.Credentials.from_service_account_info(
        info, scopes=GMAIL_SCOPES
    )
    # Delegate to the actual Gmail user
    delegated = credentials.with_subject(GMAIL_SENDER)
    return delegated


def _build_gmail_service():
    """Return an authenticated Gmail API service object."""
    credentials = _load_gmail_credentials()
    service = build("gmail", "v1", credentials=credentials, cache_discovery=False)
    log.debug("gmail_service_built", sender=GMAIL_SENDER)
    return service


# ---------------------------------------------------------------------------
# Message construction
# ---------------------------------------------------------------------------

def _build_mime_message(
    to: str,
    subject: str,
    body: str,
    reply_to_message_id: Optional[str] = None,
) -> MIMEMultipart:
    """
    Construct a MIME email message.

    Args:
        to:                  Recipient email address.
        subject:             Email subject line.
        body:                Plain-text body (will also be wrapped in basic HTML).
        reply_to_message_id: Original message-ID header for threading.
    """
    msg = MIMEMultipart("alternative")
    msg["From"] = GMAIL_SENDER
    msg["To"] = to
    msg["Subject"] = subject

    if reply_to_message_id:
        msg["In-Reply-To"] = reply_to_message_id
        msg["References"] = reply_to_message_id

    # Plain text part
    text_part = MIMEText(body, "plain", "utf-8")

    # Basic HTML part — preserves line breaks and adds minimal styling
    html_body = body.replace("\n", "<br>\n")
    html_body = (
        "<html><body style='font-family:Arial,sans-serif;font-size:15px;"
        "line-height:1.6;color:#222;max-width:680px;margin:auto;"
        "padding:24px;'>"
        f"{html_body}"
        "</body></html>"
    )
    html_part = MIMEText(html_body, "html", "utf-8")

    msg.attach(text_part)
    msg.attach(html_part)
    return msg


def _encode_message(msg: MIMEMultipart) -> dict:
    """Encode a MIME message to the base-64 format required by the Gmail API."""
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")
    return {"raw": raw}


# ---------------------------------------------------------------------------
# Public send function
# ---------------------------------------------------------------------------

def send_email(
    to: str,
    subject: str,
    body: str,
    reply_to_message_id: Optional[str] = None,
) -> bool:
    """
    Send an email via the Gmail API.

    Args:
        to:                  Recipient address.
        subject:             Subject line.
        body:                Plain-text body content.
        reply_to_message_id: Optional message-ID for reply threading.

    Returns:
        True on success, False on failure (errors are logged but not raised
        so the webhook response is still returned to the caller).
    """
    log.info(
        "sending_email",
        to=to,
        subject=subject,
        has_reply_id=bool(reply_to_message_id),
    )

    try:
        service = _build_gmail_service()
        msg = _build_mime_message(to, subject, body, reply_to_message_id)
        encoded = _encode_message(msg)

        sent = (
            service.users()
            .messages()
            .send(userId="me", body=encoded)
            .execute()
        )

        log.info(
            "email_sent",
            to=to,
            subject=subject,
            gmail_message_id=sent.get("id"),
        )
        return True

    except HttpError as exc:
        log.error(
            "gmail_api_error",
            to=to,
            subject=subject,
            status=exc.status_code,
            error=str(exc),
        )
        return False

    except EnvironmentError as exc:
        log.error("gmail_credentials_error", error=str(exc))
        return False

    except Exception as exc:
        log.error("email_send_unexpected_error", to=to, error=str(exc))
        return False
