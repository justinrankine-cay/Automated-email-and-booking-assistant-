import re
from typing import Optional


def extract_email_address(text: str) -> Optional[str]:
    match = re.search(r"[\w.+\-]+@[\w\-]+\.[\w.]+", text)
    return match.group(0) if match else None


def clean_body(body: str) -> str:
    body = re.sub(r"\n{3,}", "\n\n", body)
    return body.strip()


def parse_webhook_payload(content_type: str, data: dict) -> dict:
    """
    Normalise email fields from various inbound-parse webhook formats:
    Postmark, SendGrid Inbound Parse, Mailgun, or generic JSON.
    """
    email: dict = {}

    # Postmark
    if "FromFull" in data or "TextBody" in data:
        email["from"] = data.get("From", "")
        email["to"] = data.get("To", "")
        email["subject"] = data.get("Subject", "")
        email["body"] = data.get("TextBody", data.get("HtmlBody", ""))
        email["message_id"] = data.get("MessageID", "")

    # SendGrid / Mailgun
    elif "from" in data or "sender" in data:
        email["from"] = data.get("from", data.get("sender", ""))
        email["to"] = data.get("to", data.get("recipient", ""))
        email["subject"] = data.get("subject", "")
        email["body"] = data.get(
            "text", data.get("body-plain", data.get("stripped-text", ""))
        )
        email["message_id"] = data.get("Message-Id", data.get("message-id", ""))

    # Generic fallback
    else:
        email["from"] = str(data.get("from", data.get("From", data.get("email", ""))))
        email["to"] = str(data.get("to", data.get("To", "")))
        email["subject"] = str(data.get("subject", data.get("Subject", "")))
        email["body"] = str(
            data.get("body", data.get("text", data.get("content", "")))
        )
        email["message_id"] = str(data.get("message_id", data.get("Message-Id", "")))

    email["body"] = clean_body(email.get("body", ""))
    email["from_email"] = (
        extract_email_address(email.get("from", "")) or email.get("from", "")
    )

    return email
