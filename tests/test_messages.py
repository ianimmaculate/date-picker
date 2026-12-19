from datetime import datetime
from zoneinfo import ZoneInfo

from planner.messages import date_plan_message, format_local_date, muse_prompt


def test_date_format_and_whatsapp_message():
    when = datetime(2026, 12, 24, 18, tzinfo=ZoneInfo("Europe/Berlin"))
    formatted = format_local_date(when)
    message = date_plan_message("Sam", formatted, "Museum", "Pasta", "https://maps.test")

    assert formatted == "Thursday, 24 December 2026"
    assert "Hi Sam!" in message
    assert "https://maps.test" in message


def test_muse_prompt_only_mentions_reservation_when_selected():
    prompt = muse_prompt(
        "Sam", "Saturday 18:00", 3, "Museum", "Pasta", "", "none",
        "€€", [], "", "", "",
    )
    assert "Reservation:" not in prompt

    planned_prompt = muse_prompt(
        "Sam", "Saturday 18:00", 3, "Museum", "Pasta", "", "planned",
        "€€", [], "", "", "",
    )
    assert "reservation still to be made" in planned_prompt
