from datetime import datetime, timezone

from planner.ics import build_ics, fold_ical_line, stable_uid


def test_stable_uid_is_deterministic_and_changes_with_plan():
    start = datetime(2026, 12, 24, 18, tzinfo=timezone.utc)
    first = stable_uid("2026-12-24", start, 3, "Dinner", "Cafe", "cat@example.com")
    same = stable_uid("2026-12-24", start, 3, "Dinner", "Cafe", "CAT@example.com")
    changed = stable_uid("2026-12-24", start, 3, "Dinner", "Cafe 2", "cat@example.com")

    assert first == same
    assert first != changed
    assert first.endswith("@cat-date-planner")


def test_ics_uses_stable_uid_and_correct_attendee_method():
    start = datetime(2026, 12, 24, 18, tzinfo=timezone.utc)
    event = build_ics(
        "Date",
        start,
        start,
        "",
        "Dinner",
        "Partner",
        "partner@example.com",
        uid="stable@cat-date-planner",
        organizer_name="Sender",
        organizer_email="sender@example.com",
    ).decode()

    assert "METHOD:REQUEST\r\n" in event
    assert "UID:stable@cat-date-planner\r\n" in event
    assert "SEQUENCE:0\r\n" in event
    assert "ORGANIZER;CN=Sender:mailto:sender@example.com\r\n" in event
    assert "ATTENDEE;CN=Partner;RSVP=TRUE:mailto:partner@example.com\r\n" in event


def test_ics_without_organizer_email_is_publish_without_attendee():
    start = datetime(2026, 12, 24, 18, tzinfo=timezone.utc)
    event = build_ics("Date", start, start, "", "", "Partner", "partner@example.com").decode()

    assert "METHOD:PUBLISH\r\n" in event
    assert "ATTENDEE" not in event
    assert "ORGANIZER" not in event


def test_ics_line_folding_preserves_utf8_and_limits_octets():
    folded = fold_ical_line("SUMMARY:" + "Café 🐱 " * 20)
    assert all(len(line.encode("utf-8")) <= 75 for line in folded.split("\r\n"))
    assert folded.replace("\r\n ", "") == "SUMMARY:" + "Café 🐱 " * 20


def test_ics_uses_crlf_and_escapes_text():
    start = datetime(2026, 12, 24, 18, tzinfo=timezone.utc)
    event = build_ics("Date", start, start, "Street, 1", "Line one\nLine two")

    assert b"\r\n" in event
    assert b"\n" not in event.replace(b"\r\n", b"")
    assert b"LOCATION:Street\\, 1\r\n" in event
    assert b"DESCRIPTION:Line one\\nLine two\r\n" in event


def test_reservation_reminder_creates_second_event():
    start = datetime(2026, 12, 24, 18, tzinfo=timezone.utc)
    reminder = datetime(2026, 12, 22, 18, tzinfo=timezone.utc)
    event = build_ics(
        "Date", start, start, "", "", uid="stable@cat-date-planner", reminder_utc=reminder
    ).decode()

    assert event.count("BEGIN:VEVENT") == 2
    assert "SUMMARY:Reserve table\r\n" in event
    assert "DTSTART:20261222T180000Z\r\n" in event
