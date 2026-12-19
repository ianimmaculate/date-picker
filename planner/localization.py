from __future__ import annotations

LABELS_DE = {
    "🎬 Cozy movie night": "🎬 Gemütlicher Filmabend",
    "🧺 Picnic in the park": "🧺 Picknick im Park",
    "🐈 Cat café (obviously)": "🐈 Katzencafé (natürlich)",
    "⛸️ Ice skating": "⛸️ Schlittschuhlaufen",
    "🎄 Christmas market stroll": "🎄 Weihnachtsmarkt besuchen",
    "⛳ Mini golf": "⛳ Minigolf",
    "🎨 Museum wander": "🎨 Museumsbesuch",
    "🍳 Cook together": "🍳 Zusammen kochen",
    "🎤 Karaoke": "🎤 Karaoke",
    "🎲 Board game battle": "🎲 Brettspiel-Duell",
    "🌌 Stargazing walk": "🌌 Spaziergang unter Sternen",
    "✏️ Something else…": "✏️ Etwas anderes …",
    "🍝 Italian": "🍝 Italienisch",
    "🍣 Sushi": "🍣 Sushi",
    "🍜 Ramen": "🍜 Ramen",
    "🥘 Tapas": "🥘 Tapas",
    "🌱 Vegan": "🌱 Vegan",
    "🧁 Café & cake": "🧁 Café und Kuchen",
    "🌮 Street food": "🌮 Streetfood",
    "🍷 Fancy night": "🍷 Edler Abend",
    "🏠 Cook at home": "🏠 Zu Hause kochen",
    "🥐 Brunch · 11:00": "🥐 Brunch · 11:00",
    "☕ Afternoon · 15:00": "☕ Nachmittag · 15:00",
    "🌙 Dinner · 19:30": "🌙 Abendessen · 19:30",
    "🌇 Golden hour": "🌇 Goldene Stunde",
    "✨ Pick my own": "✨ Eigene Uhrzeit wählen",
    "back in winter ❄️": "im Winter wieder ❄️",
    "back in skating season ⛸️": "zurück in der Eislaufsaison ⛸️",
    "picnic season is April–October 🌱": "Picknick-Saison ist April–Oktober 🌱",
    "not suitable at this time": "zu dieser Uhrzeit nicht geeignet",
    "vegetarian": "vegetarisch",
    "vegan": "vegan",
    "halal": "halal",
    "gluten-free": "glutenfrei",
    "No dietary restrictions specified": "Keine Ernährungswünsche angegeben",
    "At home": "Zu Hause",
    "place TBD": "Ort noch offen",
    "Reservation still to be made": "Reservierung muss noch gemacht werden",
    "Table reserved": "Tisch ist reserviert",
    "Ends": "Endet",
    "Allergies": "Allergien",
    "Mobility/travel": "Mobilität/Anreise",
    "Rain backup": "Regen-Alternative",
}


def localize_label(value: str, lang: str) -> str:
    if lang != "de":
        return value
    if value.startswith("🌇 Golden hour"):
        return value.replace("Golden hour", "Goldene Stunde")
    return LABELS_DE.get(value, value)
