"""
Utility helpers: structured logging and duplicate-protection cache.

Duplicate Protection Strategy
------------------------------
MVP approach uses a two-layer cache:
  1. message_id  – exact dedup if the provider sends a message ID header.
  2. content hash – SHA-256 of (sender + subject + body) for providers that
     omit or randomise message IDs.

Both caches are stored in-memory (process-local) by default.  The DuplicateCache
class exposes a clean interface so you can swap the backing store (Redis, Firestore,
Cloud Memorystore) without changing any caller code — just override `_store_set`
and `_store_has`.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import sys
from datetime import datetime, timezone
from typing import Optional


# ---------------------------------------------------------------------------
# Structured JSON Logger
# ---------------------------------------------------------------------------

class StructuredLogger:
    """
    Emits JSON log lines so Cloud Logging can parse them as structured records.

    Usage::

        log = StructuredLogger("email_handler")
        log.info("email_received", sender="john@example.com", subject="Charter inquiry")
        log.error("calendar_api_error", error=str(exc))
    """

    def __init__(self, name: str) -> None:
        self._name = name
        # Honour LOG_LEVEL env var; default INFO
        level_name = os.environ.get("LOG_LEVEL", "INFO").upper()
        self._level = getattr(logging, level_name, logging.INFO)

    def _emit(self, severity: str, event: str, **kwargs) -> None:
        record: dict = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "severity": severity,
            "logger": self._name,
            "event": event,
            **kwargs,
        }
        line = json.dumps(record, default=str)
        # Cloud Run captures stdout as logs
        if severity in ("ERROR", "CRITICAL"):
            print(line, file=sys.stderr, flush=True)
        else:
            print(line, file=sys.stdout, flush=True)

    def debug(self, event: str, **kwargs) -> None:
        if self._level <= logging.DEBUG:
            self._emit("DEBUG", event, **kwargs)

    def info(self, event: str, **kwargs) -> None:
        if self._level <= logging.INFO:
            self._emit("INFO", event, **kwargs)

    def warning(self, event: str, **kwargs) -> None:
        if self._level <= logging.WARNING:
            self._emit("WARNING", event, **kwargs)

    def error(self, event: str, **kwargs) -> None:
        self._emit("ERROR", event, **kwargs)

    def critical(self, event: str, **kwargs) -> None:
        self._emit("CRITICAL", event, **kwargs)


# Module-level default logger
log = StructuredLogger("cayman_charters")


# ---------------------------------------------------------------------------
# Duplicate Protection Cache
# ---------------------------------------------------------------------------

class DuplicateCache:
    """
    Lightweight duplicate-detection cache.

    Stores processed message fingerprints so the same inquiry is never
    replied to twice.  Backed by an in-memory set by default; replace
    ``_store_has`` / ``_store_set`` to use Redis, Firestore, etc.

    Example swap-in for Redis::

        import redis
        r = redis.Redis(...)

        cache = DuplicateCache()
        cache._store_has  = lambda key: r.exists(key)
        cache._store_set  = lambda key: r.set(key, 1, ex=86400*7)
    """

    def __init__(self) -> None:
        self._seen: set[str] = set()

    # ------------------------------------------------------------------
    # Overridable persistence layer
    # ------------------------------------------------------------------

    def _store_has(self, key: str) -> bool:
        return key in self._seen

    def _store_set(self, key: str) -> None:
        self._seen.add(key)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @staticmethod
    def _content_hash(sender: str, subject: str, body: str) -> str:
        """Return a stable SHA-256 fingerprint for an email's content."""
        raw = f"{sender.lower().strip()}|{subject.lower().strip()}|{body.strip()}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def is_duplicate(
        self,
        sender: str,
        subject: str,
        body: str,
        message_id: Optional[str] = None,
    ) -> bool:
        """
        Return True if this message has already been processed.

        Checks message_id first (if provided), then falls back to the
        content hash.
        """
        if message_id:
            key = f"msgid:{message_id}"
            if self._store_has(key):
                log.info(
                    "duplicate_detected",
                    method="message_id",
                    message_id=message_id,
                )
                return True

        content_key = f"hash:{self._content_hash(sender, subject, body)}"
        if self._store_has(content_key):
            log.info(
                "duplicate_detected",
                method="content_hash",
                sender=sender,
                subject=subject,
            )
            return True

        return False

    def mark_processed(
        self,
        sender: str,
        subject: str,
        body: str,
        message_id: Optional[str] = None,
    ) -> None:
        """Record that this message has been processed."""
        if message_id:
            self._store_set(f"msgid:{message_id}")
        self._store_set(f"hash:{self._content_hash(sender, subject, body)}")
        log.debug(
            "message_marked_processed",
            sender=sender,
            subject=subject,
            message_id=message_id,
        )


# Module-level singleton — importable by all modules
duplicate_cache = DuplicateCache()


# ---------------------------------------------------------------------------
# Misc helpers
# ---------------------------------------------------------------------------

def extract_email_address(raw: str) -> str:
    """
    Pull a bare email address from a string like 'John Doe <john@example.com>'
    or just 'john@example.com'.
    """
    if "<" in raw and ">" in raw:
        return raw.split("<")[1].split(">")[0].strip().lower()
    return raw.strip().lower()


def extract_first_name(raw_sender: str, body: str) -> Optional[str]:
    """
    Best-effort extraction of the guest's first name.

    Priority:
      1. Display name before the email address, e.g. 'Jane Smith <…>' → 'Jane'
      2. 'My name is X' / 'I'm X' patterns in the body
    """
    import re

    # Try display name
    if "<" in raw_sender:
        display = raw_sender.split("<")[0].strip().strip('"').strip("'")
        if display:
            return display.split()[0].capitalize()

    # Try body patterns
    patterns = [
        r"my name is ([A-Za-z]+)",
        r"i'?m ([A-Za-z]+)",
        r"this is ([A-Za-z]+)",
        r"^([A-Za-z]+)\s+here",
    ]
    for pattern in patterns:
        match = re.search(pattern, body, re.IGNORECASE | re.MULTILINE)
        if match:
            return match.group(1).capitalize()

    return None


def format_date_long(d) -> str:
    """Return a date as 'Monday, March 18, 2026'."""
    return d.strftime("%A, %B %-d, %Y")


def format_currency(amount: float) -> str:
    """Return a dollar amount formatted as '$1,234.00'."""
    return f"${amount:,.2f}"
