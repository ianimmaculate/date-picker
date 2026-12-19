from planner.cats import cartoon_cat_html


def test_cartoon_cat_speech_bubble_escapes_text():
    markup = cartoon_cat_html("<script>alert(1)</script>", width=9000)

    assert "<script>" not in markup
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in markup
    assert "--cat-width: 1120px" in markup
    assert "cartoon-cat-tail" in markup
