from datetime import date, time, timedelta
from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_time_stage_renders_duration_slider_without_widget_state_error():
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=15).run()
    app.session_state["lang"] = "de"
    app.run()

    assert app.session_state["lang"] == "en"

    app.session_state["stage"] = 2
    app.session_state["plan_date"] = date.today() + timedelta(days=30)
    app.session_state["start_time"] = time(19)
    app.session_state["duration_hours"] = 3.0

    app.run()

    assert not app.exception
    assert len(app.slider) == 1
    assert app.slider[0].value == 3.0
    assert app.session_state["ui_duration_hours"] == 3.0
    assert app.session_state["lang"] == "en"
    assert not any("Deutsch" in selectbox.label for selectbox in app.selectbox)
