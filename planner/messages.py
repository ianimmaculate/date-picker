from __future__ import annotations

from datetime import datetime


def format_local_date(value: datetime) -> str:
    return value.strftime("%A, %d %B %Y")


def date_plan_message(
    recipient: str,
    when: str,
    activity: str,
    food: str,
    maps_url: str = "",
) -> str:
    greeting = f"Hi {recipient}!" if recipient else "Hi!"
    message = f"{greeting} 🐱\nI can't wait for our date!\n\n📅 {when}\n🎡 {activity}\n🍽️ {food}"
    if maps_url:
        message += f"\n📍 {maps_url}"
    return message


def muse_prompt(
    partner: str,
    when: str,
    duration: float,
    activity: str,
    cuisine: str,
    restaurant: str,
    reservation_status: str,
    budget: str,
    dietary: list[str],
    allergies: str,
    mobility: str,
    rain_backup: str,
) -> str:
    reservation = {
        "planned": "reservation still to be made",
        "booked": "table reserved",
    }.get(reservation_status, "")
    reservation_line = f"Reservation: {reservation}\n" if reservation else ""
    return (
        "Improve this date plan without claiming live availability.\n\n"
        f"Guest: {partner or 'not specified'}\nWhen: {when}\nDuration: {duration:g} hours\n"
        f"Activity: {activity}\nFood: {cuisine}\nRestaurant: {restaurant or 'not chosen yet'}\n"
        f"{reservation_line}Budget per person: {budget or 'not specified'}\n"
        f"Dietary needs: {', '.join(dietary) or 'none specified'}\n"
        f"Allergies: {allergies or 'none specified'}\n"
        f"Mobility/travel: {mobility or 'not specified'}\nRain backup: {rain_backup or 'none'}\n\n"
        "Return a practical timed itinerary, two alternatives, assumptions, and a backup plan."
    )
