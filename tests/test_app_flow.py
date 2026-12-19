"""Smoke test: click through the whole planner and fail on any Streamlit exception."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def test_full_flow_has_no_exceptions():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    at.button(key="yes_btn").click().run()
    for _ in range(5):
        nxt = next(
            (b for b in at.button if b.key != "back_btn" and "Zur" not in b.label
             and "Back" not in b.label and "Überrasche" not in b.label and "Surprise" not in b.label),
            None,
        )
        if nxt is None:
            break
        nxt.click().run()
        assert not at.exception, at.exception[0].value
    assert not at.exception


def test_declined_screen_renders():
    at = AppTest.from_file(APP, default_timeout=60)
    at.query_params["declined"] = "1"
    at.run()
    assert not at.exception
