from urllib.parse import parse_qs, urlparse

from planner.encoding import decode_plan, encode_plan


def test_invite_encoding_round_trips_supported_values():
    plan = {
        "from": "Alex",
        "to": "Sam",
        "dates": ["2026-12-24", "2026-12-25"],
        "activities": ["Picnic", "Museum"],
        "area": "Berlin",
        "tz": "Europe/Berlin",
    }

    url = encode_plan(plan, "https://example.test/")
    decoded = decode_plan({key: value[0] for key, value in parse_qs(urlparse(url).query).items()})

    assert decoded["mode"] == "invite"
    assert decoded["dates"] == plan["dates"]
    assert decoded["activities"] == plan["activities"]
    assert decoded["from"] == "Alex"


def test_garbage_params_fall_back_without_raising():
    assert decode_plan({"v": "unknown", "hours": "invalid"}) == {}
    decoded = decode_plan({"v": "1", "hours": "999", "days": "broken,2026-12-24"})
    assert decoded["hours"] == 8.0
    assert decoded["dates"] == ["2026-12-24"]


def test_encoding_caps_and_rejects_excessively_long_link():
    url = encode_plan({"from": "A" * 500}, "https://example.test")
    assert len(decode_plan({"v": "1", "from": "A" * 500})["from"]) == 200
    assert len(url) < 6000
