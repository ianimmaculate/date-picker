from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

EMAIL_RE = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)
EMAIL_MAX_LENGTH = 254
START_BUFFER = timedelta(minutes=30)


def is_valid_email(value: str) -> bool:
    """Validate a practical email address shape and enforce the SMTP length cap."""
    return len(value) <= EMAIL_MAX_LENGTH and bool(EMAIL_RE.fullmatch(value))


def local_time_kind(naive: datetime, tz: ZoneInfo) -> str:
    """Return normal, gap, or ambiguous for a naive wall time in a timezone."""
    if naive.tzinfo is not None:
        raise ValueError("Expected a naive local datetime")
    candidates = []
    for fold in (0, 1):
        candidate = naive.replace(tzinfo=tz, fold=fold)
        round_trip = candidate.astimezone(timezone.utc).astimezone(tz)
        if round_trip.replace(tzinfo=None) == naive:
            candidates.append(candidate)
    if not candidates:
        return "gap"
    if len({item.utcoffset() for item in candidates}) > 1:
        return "ambiguous"
    return "normal"


def resolve_local(naive: datetime, tz: ZoneInfo) -> datetime:
    """Resolve a wall time: shift gaps to the first valid minute and use fold=0."""
    kind = local_time_kind(naive, tz)
    if kind == "ambiguous":
        return naive.replace(tzinfo=tz, fold=0)
    if kind == "normal":
        return naive.replace(tzinfo=tz, fold=0)

    candidate = naive
    for _ in range(180):
        candidate += timedelta(minutes=1)
        if local_time_kind(candidate, tz) != "gap":
            return candidate.replace(tzinfo=tz, fold=0)
    raise ValueError(f"Could not resolve nonexistent local datetime: {naive!s}")


def earliest_start(now_local: datetime, buffer: timedelta = START_BUFFER) -> datetime:
    """Return the earliest permitted local start instant."""
    return now_local + buffer


def validate_start(
    start_local: datetime,
    now_local: datetime,
    buffer: timedelta = START_BUFFER,
) -> bool:
    """Check that the date has the required lead time."""
    return start_local.astimezone(timezone.utc) > earliest_start(now_local, buffer).astimezone(
        timezone.utc
    )
