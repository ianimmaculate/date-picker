from planner.rendering import summary_card_html


def test_summary_card_escapes_script_input():
    markup = summary_card_html([("💘", "<script>alert(1)</script>")])

    assert "<script>" not in markup
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in markup
