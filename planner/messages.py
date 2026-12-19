from __future__ import annotations

from datetime import datetime

GERMAN_WEEKDAYS = (
    "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"
)
GERMAN_MONTHS = (
    "Januar", "Februar", "März", "April", "Mai", "Juni",
    "Juli", "August", "September", "Oktober", "November", "Dezember",
)


def format_local_date(value: datetime, lang: str = "en") -> str:
    if lang == "de":
        weekday = GERMAN_WEEKDAYS[value.weekday()]
        month = GERMAN_MONTHS[value.month - 1]
        return f"{weekday}, {value.day}. {month} {value.year}"
    return value.strftime("%A, %d %B %Y")


def date_plan_message(
    lang: str,
    recipient: str,
    when: str,
    activity: str,
    food: str,
    maps_url: str = "",
) -> str:
    if lang == "de":
        greeting = f"Hallo {recipient}!" if recipient else "Hallo!"
        message = f"{greeting} 🐱\nIch freue mich auf unser Date!\n\n📅 {when}\n🎡 {activity}\n🍽️ {food}"
        if maps_url:
            message += f"\n📍 {maps_url}"
        return message
    greeting = f"Hi {recipient}!" if recipient else "Hi!"
    message = f"{greeting} 🐱\nI can't wait for our date!\n\n📅 {when}\n🎡 {activity}\n🍽️ {food}"
    if maps_url:
        message += f"\n📍 {maps_url}"
    return message


def muse_prompt(
    lang: str,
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
    if lang == "de":
        reservation = {
            "planned": "Reservierung muss noch gemacht werden",
            "booked": "Tisch ist reserviert",
        }.get(reservation_status, "")
        reservation_line = f"Reservierung: {reservation}\n" if reservation else ""
        return (
            "Verbessere diesen Date-Plan, ohne Verfügbarkeit zu behaupten.\n\n"
            f"Begleitung: {partner or 'nicht angegeben'}\nZeit: {when}\nDauer: {duration:g} Stunden\n"
            f"Aktivität: {activity}\nEssen: {cuisine}\nRestaurant: {restaurant or 'noch offen'}\n"
            f"{reservation_line}Budget pro Person: {budget or 'offen'}\n"
            f"Ernährung: {', '.join(dietary) or 'keine Angabe'}\nAllergien: {allergies or 'keine Angabe'}\n"
            f"Mobilität/Anreise: {mobility or 'keine Angabe'}\nRegen-Alternative: {rain_backup or 'keine'}\n\n"
            "Gib einen zeitlich passenden Ablauf, zwei Alternativen, Annahmen und einen Backup-Plan."
        )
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
        f"Dietary needs: {', '.join(dietary) or 'none specified'}\nAllergies: {allergies or 'none specified'}\n"
        f"Mobility/travel: {mobility or 'not specified'}\nRain backup: {rain_backup or 'none'}\n\n"
        "Return a practical timed itinerary, two alternatives, assumptions, and a backup plan."
    )
