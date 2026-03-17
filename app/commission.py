"""
Concierge referral commission tracking for Cayman Exclusive Charters.

This module provides:
  - Commission calculation
  - In-memory commission store (with a clean interface for persistent storage)
  - Commission confirmation emails (to concierge + internal)
  - Reminder scheduling helpers (same-day / 3-day / 7-day)

Designed to be easily wired to Cloud Scheduler, Zapier, or any cron system.

To swap the in-memory store for a persistent one (Firestore, Postgres, etc.)
override the methods in CommissionStore:
  - save(record)
  - get(commission_id)
  - list_unpaid()
  - mark_paid(commission_id)
"""
from __future__ import annotations

import uuid
from datetime import date, datetime, timezone
from typing import Optional

from app.config import COMMISSION_REMINDER_DAYS, DEFAULT_COMMISSION_RATE
from app.email_service import send_email
from app.models import CommissionReminder, CommissionStatus, ConciergeCommission
from app.templates import (
    concierge_commission_confirmation_email,
    internal_commission_reminder_email,
)
from app.utils import StructuredLogger

log = StructuredLogger("commission")


# ---------------------------------------------------------------------------
# Commission Calculation
# ---------------------------------------------------------------------------

def calculate_commission(
    charter_total: float,
    rate: float = DEFAULT_COMMISSION_RATE,
) -> float:
    """
    Calculate concierge commission amount.

    Args:
        charter_total: Total charter revenue (after service charge).
        rate:          Commission rate as a decimal (default 0.10 = 10%).

    Returns:
        Commission amount in USD, rounded to 2 decimal places.
    """
    amount = round(charter_total * rate, 2)
    log.info(
        "commission_calculated",
        charter_total=charter_total,
        rate=rate,
        amount=amount,
    )
    return amount


# ---------------------------------------------------------------------------
# In-Memory Commission Store
# ---------------------------------------------------------------------------

class CommissionStore:
    """
    Simple in-memory store for commission records.

    Replace the internal dict with a database client to make this persistent.
    All public methods are the stable interface — callers never access _records
    directly.
    """

    def __init__(self) -> None:
        self._records: dict[str, ConciergeCommission] = {}
        self._id_map: dict[str, str] = {}   # commission_id → record key

    # ------------------------------------------------------------------
    # Write operations
    # ------------------------------------------------------------------

    def save(self, record: ConciergeCommission) -> str:
        """
        Persist a commission record and return its unique ID.

        The ID is generated here so callers don't need to manage it.
        """
        commission_id = str(uuid.uuid4())
        self._records[commission_id] = record
        log.info(
            "commission_saved",
            commission_id=commission_id,
            concierge=record.concierge_email,
            guest=record.guest_name,
            amount=record.commission_amount,
        )
        return commission_id

    def mark_paid(self, commission_id: str) -> bool:
        """Mark a commission as paid. Returns True if found, False otherwise."""
        record = self._records.get(commission_id)
        if not record:
            log.warning("commission_not_found", commission_id=commission_id)
            return False
        record.status = CommissionStatus.PAID
        record.paid_at = datetime.now(timezone.utc)
        log.info("commission_marked_paid", commission_id=commission_id)
        return True

    # ------------------------------------------------------------------
    # Read operations
    # ------------------------------------------------------------------

    def get(self, commission_id: str) -> Optional[ConciergeCommission]:
        """Retrieve a single commission record by ID."""
        return self._records.get(commission_id)

    def list_unpaid(self) -> list[tuple[str, ConciergeCommission]]:
        """Return all unpaid commission records as (id, record) tuples."""
        return [
            (cid, rec)
            for cid, rec in self._records.items()
            if rec.status == CommissionStatus.UNPAID
        ]

    def list_all(self) -> list[tuple[str, ConciergeCommission]]:
        """Return all commission records."""
        return list(self._records.items())


# Module-level singleton
commission_store = CommissionStore()


# ---------------------------------------------------------------------------
# Commission Workflow
# ---------------------------------------------------------------------------

def create_commission(
    concierge_name: str,
    concierge_email: str,
    guest_name: str,
    charter_date: date,
    charter_total: float,
    commission_rate: float = DEFAULT_COMMISSION_RATE,
    send_confirmation: bool = True,
    internal_notify_email: Optional[str] = None,
) -> tuple[str, ConciergeCommission]:
    """
    Create a new commission record, optionally sending notification emails.

    Args:
        concierge_name:      Full name of the referring concierge.
        concierge_email:     Concierge email address.
        guest_name:          Name of the guest they referred.
        charter_date:        Date of the charter.
        charter_total:       Total charter revenue.
        commission_rate:     Rate to apply (default 10%).
        send_confirmation:   Whether to email the concierge a confirmation.
        internal_notify_email: If set, also send an internal confirmation here.

    Returns:
        (commission_id, ConciergeCommission record)
    """
    amount = calculate_commission(charter_total, commission_rate)

    record = ConciergeCommission(
        concierge_name=concierge_name,
        concierge_email=concierge_email,
        guest_name=guest_name,
        charter_date=charter_date,
        charter_total=charter_total,
        commission_rate=commission_rate,
        commission_amount=amount,
    )

    commission_id = commission_store.save(record)

    if send_confirmation:
        subject, body = concierge_commission_confirmation_email(
            concierge_name=concierge_name,
            concierge_email=concierge_email,
            guest_name=guest_name,
            charter_date=charter_date,
            commission_amount=amount,
            commission_rate=commission_rate,
            charter_total=charter_total,
        )
        send_email(to=concierge_email, subject=subject, body=body)

    if internal_notify_email:
        subject, body = internal_commission_reminder_email(
            concierge_name=concierge_name,
            concierge_email=concierge_email,
            guest_name=guest_name,
            charter_date=charter_date,
            commission_amount=amount,
            reminder_day=0,
        )
        send_email(to=internal_notify_email, subject=subject, body=body)

    return commission_id, record


# ---------------------------------------------------------------------------
# Reminder Scheduling Helpers
# ---------------------------------------------------------------------------

def build_commission_reminders(
    commission_id: str,
    record: ConciergeCommission,
) -> list[CommissionReminder]:
    """
    Build a list of CommissionReminder objects for the standard reminder
    schedule (same-day, 3-day, 7-day).

    These can be:
      - Stored in a database and polled by Cloud Scheduler
      - Forwarded directly to a task queue (Cloud Tasks, Celery)
      - Passed to a Zapier webhook
      - Serialised to JSON for any external scheduler

    Returns:
        List of CommissionReminder objects, one per reminder interval.
    """
    reminders = []
    charter_datetime = datetime(
        record.charter_date.year,
        record.charter_date.month,
        record.charter_date.day,
        18,   # send reminders at 6 PM on the trigger day
        0,
        0,
        tzinfo=timezone.utc,
    )
    from datetime import timedelta

    for day_offset in COMMISSION_REMINDER_DAYS:
        scheduled_at = charter_datetime + timedelta(days=day_offset)
        reminder = CommissionReminder(
            commission_id=commission_id,
            concierge_email=record.concierge_email,
            concierge_name=record.concierge_name,
            guest_name=record.guest_name,
            charter_date=record.charter_date,
            commission_amount=record.commission_amount,
            reminder_day=day_offset,
            scheduled_at=scheduled_at,
        )
        reminders.append(reminder)

    log.info(
        "commission_reminders_built",
        commission_id=commission_id,
        reminder_days=COMMISSION_REMINDER_DAYS,
    )
    return reminders


def send_commission_reminder(
    reminder: CommissionReminder,
    internal_email: str,
) -> bool:
    """
    Send an internal commission reminder email.

    Call this from your scheduler (Cloud Scheduler HTTP target, Zapier, cron)
    when a reminder becomes due.

    Args:
        reminder:       The CommissionReminder to send.
        internal_email: The internal email address to notify.

    Returns:
        True if the email was sent successfully.
    """
    subject, body = internal_commission_reminder_email(
        concierge_name=reminder.concierge_name,
        concierge_email=reminder.concierge_email,
        guest_name=reminder.guest_name,
        charter_date=reminder.charter_date,
        commission_amount=reminder.commission_amount,
        reminder_day=reminder.reminder_day,
    )
    success = send_email(to=internal_email, subject=subject, body=body)
    if success:
        reminder.sent = True
    log.info(
        "commission_reminder_sent",
        commission_id=reminder.commission_id,
        day=reminder.reminder_day,
        success=success,
    )
    return success
