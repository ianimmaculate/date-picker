from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timedelta, timezone


def escape_ical(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\r", "\\n")
        .replace("\n", "\\n")
    )


def fold_ical_line(line: str) -> str:
    """Fold a content line to at most 75 UTF-8 octets without splitting code points."""
    parts: list[str] = []
    current = ""
    size = 0
    for char in line:
        encoded_size = len(char.encode("utf-8"))
        if size + encoded_size > 75:
            parts.append(current)
            current, size = " ", 1
        current += char
        size += encoded_size
    parts.append(current)
    return "\r\n".join(parts)


def stable_uid(
    plan_date: str,
    start_utc: datetime,
    duration_hours: float,
    activity: str,
    restaurant: str,
    partner_email: str,
) -> str:
    canonical = json.dumps(
        [
            plan_date,
            start_utc.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
            duration_hours,
            activity,
            restaurant,
            partner_email.lower(),
        ],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return f"{digest[:32]}@cat-date-planner"


def build_ics(
    title: str,
    start_utc: datetime,
    end_utc: datetime,
    location: str,
    description: str,
    attendee_name: str = "",
    attendee_email: str = "",
    *,
    uid: str | None = None,
    organizer_name: str = "",
    organizer_email: str = "",
    reminder_utc: datetime | None = None,
) -> bytes:
    fmt = "%Y%m%dT%H%M%SZ"
    has_attendee = bool(attendee_email and organizer_email)
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Cat Date Planner//EN",
        "CALSCALE:GREGORIAN",
        f"METHOD:{'REQUEST' if has_attendee else 'PUBLISH'}",
        "BEGIN:VEVENT",
        f"UID:{uid or uuid.uuid4()}",
        "SEQUENCE:0",
        f"DTSTAMP:{datetime.now(timezone.utc).strftime(fmt)}",
        f"DTSTART:{start_utc.astimezone(timezone.utc).strftime(fmt)}",
        f"DTEND:{end_utc.astimezone(timezone.utc).strftime(fmt)}",
        f"SUMMARY:{escape_ical(title)}",
        f"DESCRIPTION:{escape_ical(description)}",
    ]
    if location:
        lines.append(f"LOCATION:{escape_ical(location)}")
    if has_attendee:
        lines.extend(
            [
                (
                    f"ORGANIZER;CN={escape_ical(organizer_name or organizer_email)}:"
                    f"mailto:{organizer_email}"
                ),
                (
                    f"ATTENDEE;CN={escape_ical(attendee_name or attendee_email)};"
                    f"RSVP=TRUE:mailto:{attendee_email}"
                ),
            ]
        )
    lines.extend(
        [
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            "DESCRIPTION:Date tomorrow! 🐱",
            "TRIGGER:-P1D",
            "END:VALARM",
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            "DESCRIPTION:Date in 2 hours 🐾",
            "TRIGGER:-PT2H",
            "END:VALARM",
            "END:VEVENT",
        ]
    )
    if reminder_utc is not None:
        reminder_start = reminder_utc.astimezone(timezone.utc)
        lines.extend(
            [
                "BEGIN:VEVENT",
                f"UID:{(uid or str(uuid.uuid4()))}-reservation",
                "SEQUENCE:0",
                f"DTSTAMP:{datetime.now(timezone.utc).strftime(fmt)}",
                f"DTSTART:{reminder_start.strftime(fmt)}",
                f"DTEND:{(reminder_start + timedelta(minutes=15)).strftime(fmt)}",
                "SUMMARY:Reserve table",
                f"DESCRIPTION:{escape_ical('Reminder: reserve a table for ' + title)}",
                "END:VEVENT",
            ]
        )
    lines.append("END:VCALENDAR")
    return ("\r\n".join(fold_ical_line(line) for line in lines) + "\r\n").encode("utf-8")
