from datetime import date, time

from planner.activities import activity_season, activity_time_valid, approximate_sunset
from planner.ui import _invitation_choices, _time_choices


def test_seasonal_activity_constraints():
    assert activity_season("🎄 Christmas market stroll", date(2026, 12, 10))[0]
    assert not activity_season("🎄 Christmas market stroll", date(2026, 7, 10))[0]
    assert not activity_season("🧺 Picnic in the park", date(2026, 1, 10))[0]


def test_activity_time_constraints():
    assert activity_time_valid("Brunch", time(11, 0))
    assert not activity_time_valid("Brunch", time(13, 0))
    assert not activity_time_valid("Stargazing walk", time(15, 0))


def test_approximate_sunset_is_a_local_clock_time():
    sunset = approximate_sunset(date(2026, 6, 21))
    assert time(18, 0) <= sunset <= time(23, 0)


def test_flexible_invites_preserve_empty_and_offered_time_choices():
    empty_invite = {"mode": "recipient", "invite": {"times": []}}
    assert _invitation_choices(empty_invite, "times", ["default"]) == []
    assert _time_choices(empty_invite, date(2026, 12, 24), "Berlin") == ([], {})

    offered_invite = {"mode": "recipient", "invite": {"times": ["19:00"]}}
    labels, choices = _time_choices(offered_invite, date(2026, 12, 24), "Berlin")
    assert labels == ["19:00"]
    assert choices == {"19:00": time(19)}


def test_christmas_market_note_after_closing_is_accurate():
    valid, reason = activity_season("🎄 Christmas market stroll", date(2026, 12, 26))
    assert not valid
    assert "next winter" in reason
    assert "back in winter" not in reason
