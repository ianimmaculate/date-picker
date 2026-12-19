from datetime import datetime
from zoneinfo import ZoneInfo

from planner.messages import date_plan_message, format_local_date, muse_prompt
from planner.localization import localize_label


def test_german_date_format_and_whatsapp_message():
    when = datetime(2026, 12, 24, 18, tzinfo=ZoneInfo("Europe/Berlin"))
    formatted = format_local_date(when, "de")
    message = date_plan_message("de", "Sam", formatted, "Museum", "Pasta", "https://maps.test")

    assert formatted == "Donnerstag, 24. Dezember 2026"
    assert "Hallo Sam!" in message
    assert "https://maps.test" in message


def test_muse_prompt_only_mentions_reservation_when_selected():
    prompt = muse_prompt(
        "en", "Sam", "Saturday 18:00", 3, "Museum", "Pasta", "", "none",
        "€€", [], "", "", "",
    )
    assert "Reservation:" not in prompt

    planned_prompt = muse_prompt(
        "en", "Sam", "Saturday 18:00", 3, "Museum", "Pasta", "", "planned",
        "€€", [], "", "", "",
    )
    assert "reservation still to be made" in planned_prompt


def test_labels_are_localized_without_changing_unknown_user_text():
    assert localize_label("🎬 Cozy movie night", "de") == "🎬 Gemütlicher Filmabend"
    assert localize_label("user-created activity", "de") == "user-created activity"
    assert localize_label("🎬 Cozy movie night", "en") == "🎬 Cozy movie night"
