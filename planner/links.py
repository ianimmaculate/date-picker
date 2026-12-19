from __future__ import annotations

from urllib.parse import quote, urlencode


def google_calendar_url(title: str, start_utc, end_utc, location: str, description: str) -> str:
    fmt = "%Y%m%dT%H%M%SZ"
    return (
        "https://calendar.google.com/calendar/render?action=TEMPLATE"
        f"&text={quote(title)}&dates={start_utc.strftime(fmt)}/{end_utc.strftime(fmt)}"
        f"&details={quote(description)}&location={quote(location)}"
    )


def google_maps_restaurant_url(
    cuisine: str,
    search_area: str,
    min_rating: str = "Any",
    price_levels: list[str] | None = None,
    dietary: list[str] | None = None,
    budget: str = "",
) -> str:
    cuisine_name = cuisine.split(" ", 1)[-1]
    query = [f"{cuisine_name} restaurants" if cuisine_name != "Cook at home" else "restaurants"]
    query.append(f"near {search_area}")
    query.extend(dietary or [])
    if budget:
        query.append(f"budget {budget}")
    if min_rating != "Any":
        query.append(f"rated {min_rating} stars or higher")
    if price_levels:
        query.append(f"price level {' or '.join(price_levels)}")
    return f"https://www.google.com/maps/search/?api=1&query={quote(' '.join(query))}"


def mailto_url(email: str, subject: str, body: str) -> str:
    return f"mailto:{email}?{urlencode({'subject': subject, 'body': body})}"


def whatsapp_url(message: str) -> str:
    return f"https://wa.me/?text={quote(message)}"


def forecast_url(search_area: str) -> str:
    return f"https://www.google.com/search?{urlencode({'q': f'weather forecast {search_area}'})}"


def extract_maps_query(url: str) -> str:
    """Extract a readable place query from common Google Maps URL forms."""
    from urllib.parse import parse_qs, unquote, urlparse

    parsed = urlparse(url)
    if parsed.scheme not in {"https", "http"} or parsed.hostname not in {
        "maps.google.com",
        "www.google.com",
        "google.com",
    }:
        return ""
    query = parse_qs(parsed.query)
    for key in ("query", "q"):
        if query.get(key):
            return unquote(query[key][0])[:200]
    if "/place/" in parsed.path:
        return unquote(parsed.path.split("/place/", 1)[1].split("/", 1)[0])[:200]
    return ""
