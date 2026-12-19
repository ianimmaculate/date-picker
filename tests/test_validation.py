from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from planner.validation import (
    is_valid_email,
    local_time_kind,
    resolve_local,
)


def test_email_validation_enforces_format_and_length():
    assert is_valid_email("cat@example.com")
    assert not is_valid_email("not-an-email")
    assert not is_valid_email("cat@example")
    assert not is_valid_email("x" * 250 + "@example.com")


def test_resolve_local_moves_nonexistent_time_to_first_valid_minute():
    tz = ZoneInfo("Europe/Berlin")
    wall_time = datetime(2026, 3, 29, 2, 30)

    assert local_time_kind(wall_time, tz) == "gap"
    assert resolve_local(wall_time, tz).strftime("%Y-%m-%d %H:%M %z") == "2026-03-29 03:00 +0200"


def test_resolve_local_uses_earlier_ambiguous_occurrence():
    tz = ZoneInfo("Europe/Berlin")
    wall_time = datetime(2026, 10, 25, 2, 30)

    resolved = resolve_local(wall_time, tz)

    assert local_time_kind(wall_time, tz) == "ambiguous"
    assert resolved.fold == 0
    assert resolved.strftime("%z") == "+0200"


def test_resolve_local_rejects_aware_input():
    with pytest.raises(ValueError, match="naive"):
        resolve_local(datetime(2026, 1, 1, tzinfo=ZoneInfo("UTC")), ZoneInfo("UTC"))
