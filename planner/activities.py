from __future__ import annotations

import math
from datetime import date, time

ACTIVITIES = [
    "🎬 Cozy movie night",
    "🧺 Picnic in the park",
    "🐈 Cat café (obviously)",
    "⛸️ Ice skating",
    "🎄 Christmas market stroll",
    "⛳ Mini golf",
    "🎨 Museum wander",
    "🍳 Cook together",
    "🎤 Karaoke",
    "🎲 Board game battle",
    "🌌 Stargazing walk",
    "✏️ Something else…",
]
CUISINES = [
    "🍝 Italian", "🍣 Sushi", "🍜 Ramen", "🥘 Tapas", "🌱 Vegan",
    "🧁 Café & cake", "🌮 Street food", "🍷 Fancy night", "🏠 Cook at home",
]
TIME_PRESETS: dict[str, time | None] = {
    "🥐 Brunch · 11:00": time(11, 0),
    "☕ Afternoon · 15:00": time(15, 0),
    "🌇 Golden hour": None,
    "🌙 Dinner · 19:30": time(19, 30),
    "✨ Pick my own": None,
}

OUTDOOR_ACTIVITIES = {"Picnic in the park", "Stargazing walk", "Christmas market stroll"}
INDOOR_ACTIVITIES = [
    "🎬 Cozy movie night", "🎨 Museum wander", "🎤 Karaoke", "🎲 Board game battle"
]


def activity_season(activity: str, day: date) -> tuple[bool, str]:
    label = activity.lower()
    if "christmas market" in label:
        if day > date(day.year, 12, 23):
            return False, "markets have closed for this year, see you next winter ❄️"
        valid = date(day.year, 11, 20) <= day
        return valid, "markets open around 20 November ❄️"
    if "ice skating" in label:
        return day.month in {10, 11, 12, 1, 2, 3}, "back in skating season ⛸️"
    if "picnic" in label:
        return day.month in {4, 5, 6, 7, 8, 9, 10}, "picnic season is April–October 🌱"
    return True, ""


def activity_time_valid(activity: str, start: time) -> bool:
    label = activity.lower()
    if "brunch" in label:
        return start < time(13)
    if "stargazing" in label:
        return start >= time(16)
    return True


def approximate_sunset(day: date, latitude: float = 52.52, longitude: float = 13.405) -> time:
    """Approximate local solar sunset using the NOAA fractional-year equation."""
    day_of_year = day.timetuple().tm_yday
    gamma = 2 * math.pi / 365 * (day_of_year - 1)
    equation = 229.18 * (
        0.000075
        + 0.001868 * math.cos(gamma)
        - 0.032077 * math.sin(gamma)
        - 0.014615 * math.cos(2 * gamma)
        - 0.040849 * math.sin(2 * gamma)
    )
    declination = (
        0.006918
        - 0.399912 * math.cos(gamma)
        + 0.070257 * math.sin(gamma)
        - 0.006758 * math.cos(2 * gamma)
        + 0.000907 * math.sin(2 * gamma)
        - 0.002697 * math.cos(3 * gamma)
        + 0.00148 * math.sin(3 * gamma)
    )
    latitude_radians = math.radians(latitude)
    cos_hour_angle = (
        math.cos(math.radians(90.833))
        / (math.cos(latitude_radians) * math.cos(declination))
        - math.tan(latitude_radians) * math.tan(declination)
    )
    cos_hour_angle = max(-1, min(1, cos_hour_angle))
    solar_noon_minutes = 720 - 4 * longitude - equation
    sunset_minutes = solar_noon_minutes + 4 * math.degrees(math.acos(cos_hour_angle))
    minutes = round(sunset_minutes) % (24 * 60)
    return time(minutes // 60, minutes % 60)
