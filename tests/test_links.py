from datetime import datetime, timezone
from urllib.parse import parse_qs, urlparse

from planner.links import (
    extract_maps_query,
    forecast_url,
    google_calendar_url,
    google_maps_restaurant_url,
    mailto_url,
    whatsapp_url,
)


def test_maps_search_includes_selected_constraints():
    url = google_maps_restaurant_url(
        "🍣 Sushi", "Berlin", "4.5+", ["€€"], ["vegan", "gluten-free"], "€€"
    )
    query = parse_qs(urlparse(url).query)["query"][0]

    assert "Sushi restaurants" in query
    assert "near Berlin" in query
    assert "vegan" in query
    assert "4.5+" in query


def test_extract_maps_query_only_trusts_google_maps_hosts():
    url = "https://www.google.com/maps/search/?api=1&query=Ramen+Berlin"
    assert extract_maps_query(url) == "Ramen Berlin"
    assert extract_maps_query("https://evil.example/?q=Ramen") == ""


def test_mailto_encodes_only_query_fields():
    result = mailto_url("cat@example.com", "Date night", "Meet at 18:00")
    assert result.startswith("mailto:cat@example.com?")
    assert "subject=Date+night" in result


def test_whatsapp_and_calendar_links_have_expected_destinations():
    assert whatsapp_url("Hello cat").startswith("https://wa.me/?text=")
    start = datetime(2026, 12, 24, 18, tzinfo=timezone.utc)
    assert google_calendar_url("Date", start, start, "", "").startswith(
        "https://calendar.google.com/calendar/render?"
    )
    assert "weather+forecast+Berlin" in forecast_url("Berlin")
