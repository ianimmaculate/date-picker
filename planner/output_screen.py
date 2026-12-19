from __future__ import annotations

from datetime import datetime, time, timedelta, timezone
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import streamlit as st

from planner.activities import ACTIVITIES, CUISINES, TIME_PRESETS
from planner.encoding import encode_plan
from planner.ics import build_ics, stable_uid
from planner.links import (
    extract_maps_query,
    google_calendar_url,
    google_maps_restaurant_url,
    mailto_url,
    whatsapp_url,
)
from planner.localization import localize_label
from planner.messages import date_plan_message, format_local_date, muse_prompt
from planner.rendering import summary_card_html
from planner.validation import (
    START_BUFFER,
    is_valid_email,
    local_time_kind,
    resolve_local,
    validate_start,
)


def _text(en: str, de: str, lang: str) -> str:
    return de if lang == "de" else en


def _base_url() -> str:
    context = getattr(st, "context", None)
    current_url = getattr(context, "url", "")
    if current_url:
        parsed = urlparse(current_url)
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
    return "http://localhost:8501"


def _description(ss, place: str, reservation_text: str, lang: str) -> str:
    dietary = ", ".join(
        localize_label(item, lang) for item in ss.get("dietary", [])
    ) or _text("none specified", "keine Angabe", lang)
    fields = [
        f"{_text('Activity', 'Aktivität', lang)}: {localize_label(ss.activity, lang)}",
        f"{_text('Food', 'Essen', lang)}: {place}",
        f"{_text('Budget per person', 'Budget pro Person', lang)}: {ss.get('budget', '€€')}",
        f"{_text('Dietary', 'Ernährung', lang)}: {dietary}",
        f"{_text('Allergies', 'Allergien', lang)}: "
        f"{ss.get('allergies', '') or _text('none specified', 'keine Angabe', lang)}",
        f"{_text('Mobility/travel', 'Mobilität/Anreise', lang)}: "
        f"{ss.get('mobility', '') or _text('none specified', 'keine Angabe', lang)}",
        f"{_text('Rain backup', 'Regen-Alternative', lang)}: "
        f"{localize_label(ss.get('rain_backup', ''), lang) or _text('none', 'keine', lang)}",
    ]
    if reservation_text:
        fields.append(reservation_text)
    return "\n".join(
        fields
        + [
            _text(
                "Planned by a very persuasive cat 🐱",
                "Geplant von einer sehr überzeugenden Katze 🐱",
                lang,
            )
        ]
    )


def _plan_fields(ss, lang: str, start_local: datetime, uid: str) -> dict[str, object]:
    return {
        "from": ss.get("sender_name", ""),
        "to": ss.get("partner_name", ""),
        "sender_email": ss.get("sender_email", ""),
        "partner_email": ss.get("partner_email", ""),
        "date": start_local.date().isoformat(),
        "time": start_local.strftime("%H:%M"),
        "hours": ss.duration_hours,
        "activity": ss.activity,
        "cuisine": ss.cuisine,
        "restaurant": ss.get("restaurant", ""),
        "address": ss.get("address", ""),
        "maplink": ss.get("map_link", ""),
        "area": ss.get("search_area", ""),
        "tz": ss.tz,
        "reservation": ss.reservation_status,
        "budget": ss.get("budget", "€€"),
        "dietary": ss.get("dietary", []),
        "allergies": ss.get("allergies", ""),
        "mobility": ss.get("mobility", ""),
        "rain_backup": ss.get("rain_backup", ""),
        "reminder": str(bool(ss.get("reservation_reminder", False))).lower(),
        "uid": uid,
        "lang": lang,
    }


def render_final(ss, lang: str) -> None:
    st.markdown(
        f'<h1 class="big">{_text("It’s a date! 💘", "Es ist ein Date! 💘", lang)}</h1>'
        f'<div class="sub">{_text("Let’s make it purrfect.", "Das wird schnurrig schön.", lang)}</div>',
        unsafe_allow_html=True,
    )
    partner_label = _text("Their name", "Name der Begleitung", lang)
    email_label = _text("Their email (optional)", "E-Mail der Begleitung (optional)", lang)
    name_default = ss.get("partner_name", "")
    email_default = ss.get("partner_email", "")
    if ss.get("mode") == "recipient":
        name_default = str(ss.get("invite", {}).get("from", "")) or name_default
        email_default = str(ss.get("invite", {}).get("sender_email", "")) or email_default
    elif ss.get("mode") == "answer":
        name_default = str(ss.get("invite", {}).get("to", "")) or name_default
    c1, c2 = st.columns(2)
    ss.setdefault("summary_partner_name", name_default)
    ss.setdefault("partner_email", email_default)
    ss.setdefault("summary_sender_name", ss.get("sender_name", ""))
    ss.setdefault("summary_sender_email", ss.get("sender_email", ""))
    partner = c1.text_input(partner_label, key="summary_partner_name").strip()
    email = c2.text_input(email_label, key="partner_email").strip()
    sender_name = st.text_input(
        _text("Your name (optional)", "Dein Name (optional)", lang),
        key="summary_sender_name",
    ).strip()
    sender_email = st.text_input(
        _text("Your email (optional, for calendar invitations)", "Deine E-Mail (optional, für Kalendereinladungen)", lang),
        key="summary_sender_email",
    ).strip()
    ss.partner_name = partner
    ss.partner_email = email
    ss.sender_name = sender_name
    ss.sender_email = sender_email

    tz = ZoneInfo(ss.get("tz", "Europe/Berlin"))
    naive_start = datetime.combine(ss.plan_date, ss.start_time)
    time_kind = local_time_kind(naive_start, tz)
    start_local = resolve_local(naive_start, tz)
    if time_kind == "gap":
        st.warning(
            _text(
                f"{naive_start:%H:%M} does not exist due to daylight saving; using {start_local:%H:%M}.",
                f"{naive_start:%H:%M} existiert wegen der Zeitumstellung nicht; verwendet wird {start_local:%H:%M}.",
                lang,
            )
        )
    elif time_kind == "ambiguous":
        st.info(
            _text(
                "This local time occurs twice; the earlier occurrence is selected.",
                "Diese Ortszeit kommt zweimal vor; die frühere Uhrzeit wird verwendet.",
                lang,
            )
        )
    now_local = datetime.now(tz)
    if not validate_start(start_local, now_local):
        earliest = now_local + START_BUFFER
        st.error(
            _text(
                f"Choose a start time later than {format_local_date(earliest, lang)} at {earliest:%H:%M %Z}.",
                f"Bitte wähle einen späteren Beginn als {format_local_date(earliest, lang)} um {earliest:%H:%M %Z}.",
                lang,
            )
        )
        if st.button(_text("Edit date and time", "Datum und Uhrzeit ändern", lang)):
            ss.stage = 2
            st.rerun()
        return

    start_utc = start_local.astimezone(timezone.utc)
    end_utc = start_utc + timedelta(hours=float(ss.duration_hours))
    end_local = end_utc.astimezone(tz)
    place = ss.get("restaurant", "").strip()
    map_link = ss.get("map_link", "").strip()
    if map_link:
        place = extract_maps_query(map_link) or place or "Restaurant on Google Maps"
    if ss.get("at_home"):
        place = _text("At home", "Zu Hause", lang)
    elif not place:
        place = f"{ss.cuisine} ({_text('place TBD', 'Ort noch offen', lang)})"
    location = (
        "at home"
        if ss.get("at_home")
        else (ss.get("restaurant") or place)
    )
    if ss.get("address"):
        location = f"{location}, {ss.address}" if location != "at home" else location
    calendar_location = map_link or location
    reservation_text = {
        "planned": _text("Reservation still to be made", "Reservierung muss noch gemacht werden", lang),
        "booked": _text("Table reserved", "Tisch ist reserviert", lang),
    }.get(ss.reservation_status, "")
    title = (
        f"💘 Date with {partner}" if partner else "💘 Date night"
    )
    description = _description(ss, place, reservation_text, lang)

    display_when = (
        f"{format_local_date(start_local, lang)}, {start_local:%H:%M} – "
        f"{format_local_date(end_local, lang) + ', ' if end_local.date() != start_local.date() else ''}"
        f"{end_local:%H:%M} ({tz.key})"
    )
    rows = [
        ("📅", format_local_date(start_local, lang)),
        ("⏰", f"{start_local:%H:%M} – {end_local:%H:%M} ({tz.key})"),
        ("🎡", localize_label(ss.activity, lang)),
        ("🍽️", f"{place}{' · ' + reservation_text if reservation_text else ''}"),
        ("💶", f"{ss.get('budget', '€€')} {_text('per person', 'pro Person', lang)}"),
        (
            "🥗",
            ", ".join(localize_label(item, lang) for item in ss.get("dietary", []))
            or _text("No dietary restrictions specified", "Keine Ernährungswünsche angegeben", lang),
        ),
    ]
    if end_local.date() != start_local.date():
        rows.append(("🌙", f"{_text('Ends', 'Endet', lang)} {format_local_date(end_local, lang)}"))
    if ss.get("allergies"):
        rows.append(("⚠️", f"{_text('Allergies', 'Allergien', lang)}: {ss.allergies}"))
    if ss.get("mobility"):
        rows.append(("♿", f"{_text('Mobility/travel', 'Mobilität/Anreise', lang)}: {ss.mobility}"))
    if location:
        rows.append(("📍", location))
    if ss.get("rain_backup"):
        rows.append(
            ("🌧️", f"{_text('Rain backup', 'Regen-Alternative', lang)}: {localize_label(ss.rain_backup, lang)}")
        )
    st.markdown(summary_card_html(rows), unsafe_allow_html=True)
    if map_link:
        st.link_button(_text("📍 Open restaurant in Google Maps", "📍 Restaurant in Google Maps öffnen", lang), map_link)

    uid = ss.get("uid") or stable_uid(
        ss.plan_date.isoformat(), start_utc, float(ss.duration_hours), ss.activity, place, email
    )
    ss.uid = uid
    email_valid = not email or is_valid_email(email)
    sender_valid = not sender_email or is_valid_email(sender_email)
    if not email_valid:
        st.error(_text("That email address looks invalid.", "Diese E-Mail-Adresse scheint ungültig zu sein.", lang))
    if not sender_valid:
        st.error(_text("Your sender email looks invalid.", "Deine Absender-E-Mail scheint ungültig zu sein.", lang))
    use_attendee = bool(email and email_valid and sender_email and sender_valid)
    reminder_utc = (
        start_utc - timedelta(days=2)
        if ss.get("reservation_status") == "planned" and ss.get("reservation_reminder")
        else None
    )
    if reminder_utc and reminder_utc <= datetime.now(timezone.utc):
        st.warning(
            _text(
                "The two-day reservation reminder would be in the past, so it was omitted.",
                "Die Reservierungserinnerung zwei Tage vorher läge in der Vergangenheit und wurde ausgelassen.",
                lang,
            )
        )
        reminder_utc = None
    ics = build_ics(
        title,
        start_utc,
        end_utc,
        calendar_location,
        description,
        partner if use_attendee else "",
        email if use_attendee else "",
        uid=uid,
        organizer_name=sender_name,
        organizer_email=sender_email if sender_valid else "",
        reminder_utc=reminder_utc,
    )
    st.download_button(
        _text("📥 Save .ics calendar invite", "📥 Kalenderdatei .ics speichern", lang),
        ics,
        file_name="date-night.ics",
        mime="text/calendar",
        type="primary",
        use_container_width=True,
    )
    st.link_button(
        _text("📅 Add to Google Calendar", "📅 Zu Google Kalender hinzufügen", lang),
        google_calendar_url(title, start_utc, end_utc, calendar_location, description),
        use_container_width=True,
    )
    if email and email_valid:
        mail_body = f"{display_when}\n🎡 {ss.activity}\n🍽️ {place}\n{description}"
        st.link_button(
            _text("💌 Send plan by email", "💌 Plan per E-Mail senden", lang),
            mailto_url(email, title, mail_body),
            use_container_width=True,
            disabled=False,
        )
    else:
        st.caption(_text("Add a valid email address to enable email sharing.", "Gib eine gültige E-Mail-Adresse für den E-Mail-Versand ein.", lang))

    if ss.reservation_status == "planned":
        st.subheader(_text("Reservation checklist", "Reservierungs-Checkliste", lang))
        st.checkbox(
            _text("Add a reminder 2 days before", "Erinnerung 2 Tage vorher hinzufügen", lang),
            key="reservation_reminder",
        )
        st.code(
            f"Guten Tag, ich möchte für den {format_local_date(start_local, 'de')} "
            f"um {start_local:%H:%M} Uhr einen Tisch für 2 Personen reservieren. "
            f"Der Name ist {sender_name or partner or '[Name]'}.",
            language="text",
        )
        st.caption(_text("Download the calendar file again after changing the reminder.", "Lade die Kalenderdatei nach Änderung der Erinnerung erneut herunter.", lang))

    if ss.get("outdoor") and (start_local.date() - now_local.date()).days <= 14:
        st.link_button(
            _text("🌦️ Check the forecast", "🌦️ Wettervorhersage ansehen", lang),
            ss.forecast_url,
        )

    st.subheader(_text("Share on WhatsApp", "Per WhatsApp teilen", lang))
    message_lang = st.radio(
        _text("Message language", "Nachrichtensprache", lang),
        ["English", "Deutsch"],
        index=0 if lang == "en" else 1,
        horizontal=True,
        key="whatsapp_language",
    )
    msg_lang = "de" if message_lang == "Deutsch" else "en"
    maps_for_message = map_link or (
        google_maps_restaurant_url(
            ss.cuisine,
            ss.get("search_area", ""),
            ss.get("min_rating", "Any"),
            [],
            ss.get("dietary", []),
            ss.get("budget", ""),
        )
        if ss.get("search_area") and not ss.get("at_home")
        else ""
    )
    message = date_plan_message(
        msg_lang,
        partner,
        display_when,
        localize_label(ss.activity, msg_lang),
        localize_label(place, msg_lang),
        maps_for_message,
    )
    st.link_button(
        _text("🐾 Share date plan", "🐾 Date-Plan teilen", lang),
        whatsapp_url(message),
        use_container_width=True,
    )

    st.subheader(_text("Want Muse to refine the plan?", "Möchtest du den Plan mit Muse verfeinern?", lang))
    st.code(
        muse_prompt(
            lang,
            partner,
            display_when,
            float(ss.duration_hours),
            ss.activity,
            ss.cuisine,
            place,
            ss.reservation_status,
            ss.get("budget", "€€"),
            ss.get("dietary", []),
            ss.get("allergies", ""),
            ss.get("mobility", ""),
            ss.get("rain_backup", ""),
        ),
        language="text",
    )

    if ss.get("mode") == "recipient":
        invite = ss.get("invite", {})
        response_plan = _plan_fields(ss, lang, start_local, uid)
        response_plan["from"] = sender_name
        response_plan["to"] = partner
        response_plan["sender_email"] = sender_email
        response_plan["dates"] = [ss.plan_date.isoformat()]
        response_plan["times"] = [ss.start_time.strftime("%H:%M")]
        response_plan["activities"] = [ss.activity]
        response_plan["cuisines"] = [ss.cuisine]
        response_plan["dietary"] = ss.get("dietary", [])
        response_url = encode_plan(response_plan, _base_url(), answer=True)
        st.subheader(_text("Send your answer back", "Antwort zurücksenden", lang))
        st.code(response_url, language="text")
        answer_text = f"{partner or 'Thank you'} — I accepted! Here is our plan: {display_when}, {ss.activity}, {place}. {response_url}"
        st.link_button(
            _text("📲 Send answer via WhatsApp", "📲 Antwort per WhatsApp senden", lang),
            whatsapp_url(answer_text),
        )
        if invite.get("sender_email") and is_valid_email(str(invite["sender_email"])):
            st.link_button(
                _text("💌 Send answer by email", "💌 Antwort per E-Mail senden", lang),
                mailto_url(
                    str(invite["sender_email"]),
                    _text("Date invite response", "Antwort auf die Date-Einladung", lang),
                    f"{answer_text}\n\n{response_url}",
                ),
            )
    elif ss.get("mode") == "create":
        _render_invite_creator(ss, lang, start_local, display_when, uid, place, maps_for_message)

    st.subheader(_text("Edit a section", "Abschnitt bearbeiten", lang))
    edits = st.columns(4)
    labels = (
        _text("Date", "Datum", lang),
        _text("Time", "Uhrzeit", lang),
        _text("Activity", "Aktivität", lang),
        _text("Food", "Essen", lang),
    )
    for column, stage, label in zip(edits, (1, 2, 3, 4), labels):
        if column.button(label, key=f"edit_stage_{stage}"):
            ss.return_to_summary = True
            ss.stage = stage
            st.rerun()
    if st.button(_text("🔄 Start over", "🔄 Neu starten", lang)):
        _reset_plan(ss)
        st.query_params.clear()
        st.rerun()
    st.markdown(
        '<div class="pixel-cat-scene" aria-hidden="true">'
        '<span class="pixel-cat pixel-cat--lilac"></span>'
        '<span class="pixel-cat pixel-cat--walker"></span>'
        '<span class="pixel-cat pixel-cat--mint"></span></div>',
        unsafe_allow_html=True,
    )


def _reset_plan(ss) -> None:
    keep_tz = ss.get("tz", "Europe/Berlin")
    for key in list(ss.keys()):
        del ss[key]
    ss.tz = keep_tz
    ss.stage = 0
    ss.mode = "create"
    ss.query_applied = True


def _render_invite_creator(ss, lang, start_local, display_when, uid, place, maps_url) -> None:
    st.subheader(_text("Create an invite link", "Einladungslink erstellen", lang))
    flexible_label = _text("Recipient chooses from options", "Begleitung wählt aus Optionen", lang)
    fixed_label = _text("Fixed plan", "Fester Plan", lang)
    invite_type = st.radio(
        _text("Invite type", "Einladungstyp", lang),
        [fixed_label, flexible_label],
        horizontal=True,
        key="invite_type",
    )
    flexibility = invite_type == flexible_label
    plan = _plan_fields(ss, lang, start_local, uid)
    if flexibility:
        today = datetime.now(ZoneInfo(ss.tz)).date()
        date_options = [today + timedelta(days=offset) for offset in range(1, 181)]
        offered_dates = st.multiselect(
            _text("Offer up to four dates", "Bis zu vier Termine anbieten", lang),
            date_options,
            default=[ss.plan_date] if ss.plan_date in date_options else [],
            max_selections=4,
            format_func=lambda value: format_local_date(
                datetime.combine(value, time.min), lang
            ),
            key="invite_dates",
        )
        offered_times = st.multiselect(
            _text("Time choices", "Uhrzeitoptionen", lang),
            list(TIME_PRESETS),
            default=[next((label for label, value in TIME_PRESETS.items() if value == ss.start_time), list(TIME_PRESETS)[-1])],
            key="invite_times",
            format_func=lambda value: localize_label(value, lang),
        )
        activity_options = list(ACTIVITIES[:-1])
        if ss.activity not in activity_options:
            activity_options.append(ss.activity)
        offered_activities = st.multiselect(
            _text("Activity choices", "Aktivitäten", lang),
            activity_options,
            default=[ss.activity] if ss.activity in activity_options else [],
            key="invite_activities",
            format_func=lambda value: localize_label(value, lang),
        )
        offered_cuisines = st.multiselect(
            _text("Food choices", "Essensoptionen", lang),
            CUISINES,
            default=[ss.cuisine] if ss.cuisine in CUISINES else [],
            key="invite_cuisines",
            format_func=lambda value: localize_label(value, lang),
        )
        plan["dates"] = [value.isoformat() for value in offered_dates]
        plan["times"] = offered_times
        plan["activities"] = offered_activities
        plan["cuisines"] = offered_cuisines
        plan["flexible"] = "true"
    else:
        plan["dates"] = [ss.plan_date.isoformat()]
        plan["times"] = [ss.start_time.strftime("%H:%M")]
        plan["activities"] = [ss.activity]
        plan["cuisines"] = [ss.cuisine]
        plan["flexible"] = "false"
    if flexibility and not all(
        plan.get(key) for key in ("dates", "times", "activities", "cuisines")
    ):
        st.error(
            _text(
                "Choose at least one date, time, activity, and food option for a flexible invite.",
                "Wähle für eine flexible Einladung mindestens einen Termin, eine Uhrzeit, eine Aktivität und eine Essensoption.",
                lang,
            )
        )
        return
    try:
        invite_url = encode_plan(plan, _base_url())
    except ValueError as exc:
        st.error(str(exc))
        return
    st.code(invite_url, language="text")
    st.link_button(
        _text("🔗 Open invite", "🔗 Einladung öffnen", lang),
        invite_url,
        use_container_width=True,
    )
    invite_message = date_plan_message(
        lang,
        str(plan.get("to", "")),
        display_when,
        ss.activity,
        place,
        maps_url,
    )
    st.link_button(
        _text("📲 Share invite on WhatsApp", "📲 Einladung per WhatsApp teilen", lang),
        whatsapp_url(invite_message + "\n" + invite_url),
        use_container_width=True,
    )
