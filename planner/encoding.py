from __future__ import annotations

import json
from datetime import date, time
from urllib.parse import urlencode

MAX_TEXT_LENGTH = 200
MAX_DATES = 4
MAX_URL_LENGTH = 6000
SUPPORTED_VERSION = "1"


def _cap(value: str, length: int = MAX_TEXT_LENGTH) -> str:
    return value.strip()[:length]


def encode_plan(plan: dict[str, object], base_url: str, *, answer: bool = False) -> str:
    params: dict[str, str] = {"v": SUPPORTED_VERSION}
    params["answer" if answer else "mode"] = "1" if answer else "invite"
    for key in (
        "from", "to", "area", "tz", "activity", "cuisine", "restaurant", "address",
        "maplink", "rain_backup", "search_area",
    ):
        value = plan.get(key)
        if isinstance(value, str) and value:
            params[key] = _cap(value)
    dates = plan.get("dates", [])
    if isinstance(dates, list):
        params["days"] = ",".join(str(item) for item in dates[:MAX_DATES])
    for key in ("times", "activities", "cuisines", "dietary", "prices"):
        value = plan.get(key)
        if isinstance(value, list):
            params[key] = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    for key in (
        "hours", "date", "time", "reservation", "partner_email", "sender_email",
        "budget", "mobility", "allergies", "activity_custom", "lang", "uid",
        "flexible", "reminder", "when",
    ):
        value = plan.get(key)
        if value is not None and value != "":
            params[key] = str(value)[:MAX_TEXT_LENGTH]
    query = urlencode(params)
    result = f"{base_url}?{query}"
    if len(result) > MAX_URL_LENGTH:
        raise ValueError("Invite link is too long; shorten free-text fields.")
    return result


def decode_plan(params) -> dict[str, object]:
    """Read versioned query parameters; malformed/unknown values safely use defaults."""
    try:
        version = str(params.get("v", ""))
        if version != SUPPORTED_VERSION:
            return {}
        values: dict[str, object] = {}
        for key in ("from", "to", "area", "tz", "activity", "cuisine", "restaurant",
                    "address", "maplink", "rain_backup", "search_area", "date", "time", "reservation", "partner_email",
                    "sender_email", "budget", "mobility", "allergies", "activity_custom",
                    "lang", "uid", "flexible", "reminder", "when"):
            raw = params.get(key)
            if raw is not None:
                values[key] = _cap(str(raw))
        if params.get("days"):
            valid_dates = []
            for candidate in str(params.get("days")).split(",")[:MAX_DATES]:
                try:
                    valid_dates.append(date.fromisoformat(candidate).isoformat())
                except ValueError:
                    continue
            values["dates"] = valid_dates
        for key in ("times", "activities", "cuisines", "dietary", "prices"):
            raw = params.get(key)
            if raw:
                try:
                    parsed = json.loads(str(raw))
                    if isinstance(parsed, list):
                        values[key] = [str(item)[:MAX_TEXT_LENGTH] for item in parsed[:30]]
                except (json.JSONDecodeError, TypeError):
                    continue
        if params.get("hours"):
            try:
                values["hours"] = max(1.0, min(8.0, float(params.get("hours"))))
            except (ValueError, TypeError):
                pass
        if params.get("mode") == "invite":
            values["mode"] = "invite"
        if params.get("answer") == "1":
            values["answer"] = True
        return values
    except (ValueError, TypeError, OverflowError):
        return {}


def serialize_time(value: time) -> str:
    return value.strftime("%H:%M")
