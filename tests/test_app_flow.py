"""AppTest smoke tests: click through each screen and fail on any Streamlit exception."""

from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
SKIP = ("Back", "Surprise")


def new_app(**params) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60)
    for key, value in params.items():
        at.query_params[key] = value
    return at.run()


def click_next(at: AppTest) -> AppTest:
    button = next(b for b in at.button if not any(word in b.label for word in SKIP))
    return button.click().run()


def invite_params(**extra) -> dict[str, str]:
    day = (date.today() + timedelta(days=10)).isoformat()
    base = {"v": "1", "mode": "invite", "from": "Ian", "to": "Sam", "tz": "Europe/Berlin",
            "days": day, "times": '["19:30"]', "activities": '["🎬 Cozy movie night"]',
            "cuisines": '["🍝 Italian"]', "hours": "3"}
    return {**base, **extra}


def test_full_flow_has_no_exceptions():
    at = new_app()
    assert not at.exception
    at.button(key="yes_btn").click().run()
    for _ in range(4):  # date, time, activity, food -> summary
        at = click_next(at)
        assert not at.exception, at.exception[0].value
        if at.session_state.stage == 4:
            assert at.select_slider(key="ui_budget")
            assert at.text_input(key="ui_allergies")
    assert at.text_input(key="ui_summary_partner_email")
    assert any("It’s a date" in m.value for m in at.markdown)


def test_declined_screen_renders():
    at = new_app(declined="1")
    assert not at.exception
    assert [b.label for b in at.button] == ["Start over"]


def test_german_is_gone():
    at = new_app()
    assert not at.selectbox  # no language picker
    assert [b.label for b in at.button] == ["Yes! 💖", "No 🙀"]


def test_past_date_blocks_next():
    at = new_app()
    at.button(key="yes_btn").click().run()
    at.date_input(key="date_input").set_value(date.today() - timedelta(days=2)).run()
    assert any("already passed" in e.value for e in at.error)
    next_button = next(b for b in at.button if b.label.startswith("Next"))
    assert next_button.disabled


def test_recipient_sees_their_name_and_gets_to_choose():
    two_days = ",".join(
        (date.today() + timedelta(days=n)).isoformat() for n in (10, 11)
    )
    at = new_app(**invite_params(days=two_days))  # several options, no flexible flag
    assert any("Hi Sam!" in s.value for s in at.markdown)
    at.button(key="yes_btn").click().run()
    assert not at.exception
    assert at.radio, "recipient should land on the date-choice step, not the summary"


def test_fixed_invite_goes_straight_to_summary():
    at = new_app(**invite_params())
    at.button(key="yes_btn").click().run()
    assert not at.exception
    assert at.text_input(key="ui_summary_sender_name").value == "Sam"  # recipient's own name
    assert at.text_input(key="ui_summary_partner_name").value == "Ian"


def test_answer_link_names_are_not_swapped():
    # Sam replied to Ian: in the reply link `from` is Sam and `to` is Ian.
    at = new_app(**{
        "v": "1", "answer": "1", "from": "Sam", "to": "Ian", "tz": "Europe/Berlin",
        "date": (date.today() + timedelta(days=10)).isoformat(), "time": "19:30",
        "activity": "🎬 Cozy movie night", "cuisine": "🍝 Italian", "hours": "3",
        "sender_email": "sam@example.com", "partner_email": "ian@example.com",
    })
    assert not at.exception
    assert at.text_input(key="ui_summary_partner_name").value == "Sam"
    assert at.text_input(key="ui_summary_sender_name").value == "Ian"
    assert at.text_input(key="ui_summary_partner_email").value == "sam@example.com"
    assert at.text_input(key="ui_summary_sender_email").value == "ian@example.com"


def test_cook_at_home_forgets_restaurant_search():
    at = new_app()
    at.button(key="yes_btn").click().run()
    for _ in range(3):
        at = click_next(at)
    assert at.session_state.stage == 4
    at.text_input(key="ui_restaurant_search_area").set_value("Munich").run()
    assert at.session_state.search_area == "Munich"
    at.radio(key="cuisine_choice").set_value("🏠 Cook at home").run()
    assert not at.exception
    assert at.session_state.search_area == ""


def test_urlencode_helper_sanity():
    assert "from=Ian" in urlencode(invite_params())
