from __future__ import annotations

from html import escape


def summary_card_html(rows: list[tuple[str, str]]) -> str:
    """Build the summary card while escaping every value that enters HTML."""
    rendered = []
    for icon, value in rows:
        rendered.append(
            '<div class="row"><span class="k">'
            f"{escape(icon)}</span><span class=\"v\">{escape(value)}</span></div>"
        )
    return '<div class="card">' + "".join(rendered) + "</div>"
