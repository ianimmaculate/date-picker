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
from planner.messages import date_plan_message, format_local_date, muse_prompt
from planner.rendering import summary_card_html
from planner.validation import (
    START_BUFFER,
    is_valid_email,
    local_time_kind,
    resolve_local,
    validate_start,
)


def _base_url() -> str:
    context = getattr(st, "context", None)
    current_url = getattr(context, "url", "")
    if current_url:
        parsed = urlparse(current_url)
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
    return "http://localhost:8501"


def _description(ss, place: str, reservation_text: str) -> str:
    dietary = ", ".join(
        item for item in ss.get("dietary", [])
    ) or "none specified"
    fields = [
        f"Activity: {ss.activity}",
        f"Food: {place}",
        f"Budget per person: {ss.get('budget', '€€')}",
        f"Dietary: {dietary}",
        f"Allergies: "
        f"{ss.get('allergies', '') or 'none specified'}",
        f"Mobility/travel: "
        f"{ss.get('mobility', '') or 'none specified'}",
        f"Rain backup: "
        f"{ss.get('rain_backup', '') or 'none'}",
    ]
    if reservation_text:
        fields.append(reservation_text)
    return "\n".join(
        fields
        + [
            "Planned by a very persuasive cat 🐱"
        ]
    )


def _plan_fields(ss, start_local: datetime, uid: str) -> dict[str, object]:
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
    }


def render_final(ss) -> None:
    st.markdown(
        '<h1 class="big">It’s a date! 💘</h1>'
        '<div class="sub">Let’s make it purrfect.</div>',
        unsafe_allow_html=True,
    )
    partner_label = "Their name"
    email_label = "Their email (optional)"
    name_default = ss.get("partner_name", "")
    email_default = ss.get("partner_email", "")
    my_name_default = ss.get("sender_name", "")
    my_email_default = ss.get("sender_email", "")
    invite = ss.get("invite", {})
    if ss.get("mode") == "recipient":
        # The viewer is the invitee: "their" details are the sender's, "your" details are `to`.
        name_default = str(invite.get("from", "")) or name_default
        email_default = str(invite.get("sender_email", "")) or email_default
        my_name_default = str(invite.get("to", "")) or my_name_default
    elif ss.get("mode") == "answer":
        # The viewer is the original sender reading a reply: in the link, `from` is the replier.
        name_default = str(invite.get("from", "")) or name_default
        email_default = str(invite.get("sender_email", "")) or email_default
        my_name_default = str(invite.get("to", "")) or my_name_default
        my_email_default = str(invite.get("partner_email", "")) or my_email_default
    c1, c2 = st.columns(2)
    ss.setdefault("ui_summary_partner_name", name_default)
    ss.setdefault("ui_summary_partner_email", email_default)
    ss.setdefault("ui_summary_sender_name", my_name_default)
    ss.setdefault("ui_summary_sender_email", my_email_default)
    partner = c1.text_input(partner_label, key="ui_summary_partner_name").strip()
    email = c2.text_input(email_label, key="ui_summary_partner_email").strip()
    sender_name = st.text_input(
        "Your name (optional)",
        key="ui_summary_sender_name",
    ).strip()
    sender_email = st.text_input(
        "Your email (optional, for calendar invitations)",
        key="ui_summary_sender_email",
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
            f"{naive_start:%H:%M} does not exist due to daylight saving; using {start_local:%H:%M}."
        )
    elif time_kind == "ambiguous":
        st.info(
            "This local time occurs twice; the earlier occurrence is selected."
        )
    now_local = datetime.now(tz)
    if not validate_start(start_local, now_local):
        earliest = now_local + START_BUFFER
        st.error(
            f"Choose a start time later than {format_local_date(earliest)} at {earliest:%H:%M %Z}."
        )
        if st.button("Edit date and time"):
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
        place = "At home"
    elif not place:
        place = f"{ss.cuisine} (place TBD)"
    location = (
        "at home"
        if ss.get("at_home")
        else (ss.get("restaurant") or place)
    )
    if ss.get("address"):
        location = f"{location}, {ss.address}" if location != "at home" else location
    calendar_location = map_link or location
    reservation_text = {
        "planned": "Reservation still to be made",
        "booked": "Table reserved",
    }.get(ss.reservation_status, "")
    title = (
        f"💘 Date with {partner}" if partner else "💘 Date night"
    )
    description = _description(ss, place, reservation_text)

    display_when = (
        f"{format_local_date(start_local)}, {start_local:%H:%M} – "
        f"{format_local_date(end_local) + ', ' if end_local.date() != start_local.date() else ''}"
        f"{end_local:%H:%M} ({tz.key})"
    )
    rows = [
        ("📅", format_local_date(start_local)),
        ("⏰", f"{start_local:%H:%M} – {end_local:%H:%M} ({tz.key})"),
        ("🎡", ss.activity),
        ("🍽️", f"{place}{' · ' + reservation_text if reservation_text else ''}"),
        ("💶", f"{ss.get('budget', '€€')} per person"),
        (
            "🥗",
            ", ".join(item for item in ss.get("dietary", []))
            or "No dietary restrictions specified",
        ),
    ]
    if end_local.date() != start_local.date():
        rows.append(("🌙", f"Ends {format_local_date(end_local)}"))
    if ss.get("allergies"):
        rows.append(("⚠️", f"Allergies: {ss.allergies}"))
    if ss.get("mobility"):
        rows.append(("♿", f"Mobility/travel: {ss.mobility}"))
    if location:
        rows.append(("📍", location))
    if ss.get("rain_backup"):
        rows.append(
            ("🌧️", f"Rain backup: {ss.rain_backup}")
        )
    st.markdown(summary_card_html(rows), unsafe_allow_html=True)
    if map_link:
        st.link_button("📍 Open restaurant in Google Maps", map_link)

    uid = ss.get("uid") or stable_uid(
        ss.plan_date.isoformat(), start_utc, float(ss.duration_hours), ss.activity, place, email
    )
    ss.uid = uid
    email_valid = not email or is_valid_email(email)
    sender_valid = not sender_email or is_valid_email(sender_email)
    if not email_valid:
        st.error("That email address looks invalid.")
    if not sender_valid:
        st.error("Your sender email looks invalid.")
    use_attendee = bool(email and email_valid and sender_email and sender_valid)
    reminder_utc = (
        start_utc - timedelta(days=2)
        if ss.get("reservation_status") == "planned" and ss.get("reservation_reminder")
        else None
    )
    if reminder_utc and reminder_utc <= datetime.now(timezone.utc):
        st.warning(
            "The two-day reservation reminder would be in the past, so it was omitted."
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
        "📥 Save .ics calendar invite",
        ics,
        file_name="date-night.ics",
        mime="text/calendar",
        type="primary",
        use_container_width=True,
    )
    st.link_button(
        "📅 Add to Google Calendar",
        google_calendar_url(title, start_utc, end_utc, calendar_location, description),
        use_container_width=True,
    )
    if email and email_valid:
        mail_body = f"{display_when}\n🎡 {ss.activity}\n🍽️ {place}\n{description}"
        st.link_button(
            "💌 Send plan by email",
            mailto_url(email, title, mail_body),
            use_container_width=True,
            disabled=False,
        )
    else:
        st.caption("Add a valid email address to enable email sharing.")

    if ss.reservation_status == "planned":
        st.subheader("Reservation checklist")
        st.checkbox(
            "Add a reminder 2 days before",
            key="reservation_reminder",
        )
        st.code(
            f"Hello, I'd like to book a table for 2 on {format_local_date(start_local)} "
            f"at {start_local:%H:%M}. The name is {sender_name or partner or '[name]'}.",
            language="text",
        )
        st.caption("Download the calendar file again after changing the reminder.")

    if ss.get("outdoor") and (start_local.date() - now_local.date()).days <= 14:
        st.link_button(
            "🌦️ Check the forecast",
            ss.forecast_url,
        )

    st.subheader("Share on WhatsApp")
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
        partner,
        display_when,
        ss.activity,
        place,
        maps_for_message,
    )
    st.link_button(
        "🐾 Share date plan",
        whatsapp_url(message),
        use_container_width=True,
    )

    st.subheader("Want Muse to refine the plan?")
    st.code(
        muse_prompt(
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
        response_plan = _plan_fields(ss, start_local, uid)
        response_plan["from"] = sender_name
        response_plan["to"] = partner
        response_plan["sender_email"] = sender_email
        response_plan["dates"] = [ss.plan_date.isoformat()]
        response_plan["times"] = [ss.start_time.strftime("%H:%M")]
        response_plan["activities"] = [ss.activity]
        response_plan["cuisines"] = [ss.cuisine]
        response_plan["dietary"] = ss.get("dietary", [])
        response_url = encode_plan(response_plan, _base_url(), answer=True)
        st.subheader("Send your answer back")
        st.code(response_url, language="text")
        answer_text = f"{partner or 'Thank you'} — I accepted! Here is our plan: {display_when}, {ss.activity}, {place}. {response_url}"
        st.link_button(
            "📲 Send answer via WhatsApp",
            whatsapp_url(answer_text),
        )
        if invite.get("sender_email") and is_valid_email(str(invite["sender_email"])):
            st.link_button(
                "💌 Send answer by email",
                mailto_url(
                    str(invite["sender_email"]),
                    "Date invite response",
                    f"{answer_text}\n\n{response_url}",
                ),
            )
    elif ss.get("mode") == "create":
        _render_invite_creator(ss, start_local, display_when, uid, place, maps_for_message)

    st.subheader("Edit a section")
    edits = st.columns(4)
    labels = (
        "Date",
        "Time",
        "Activity",
        "Food",
    )
    for column, stage, label in zip(edits, (1, 2, 3, 4), labels):
        if column.button(label, key=f"edit_stage_{stage}"):
            ss.return_to_summary = True
            ss.stage = stage
            st.rerun()
    if st.button("🔄 Start over"):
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


def _render_invite_creator(ss, start_local, display_when, uid, place, maps_url) -> None:
    st.subheader("Create an invite link")
    flexible_label = "Recipient chooses from options"
    fixed_label = "Fixed plan"
    invite_type = st.radio(
        "Invite type",
        [fixed_label, flexible_label],
        horizontal=True,
        key="invite_type",
    )
    flexibility = invite_type == flexible_label
    plan = _plan_fields(ss, start_local, uid)
    if flexibility:
        today = datetime.now(ZoneInfo(ss.tz)).date()
        date_options = [today + timedelta(days=offset) for offset in range(1, 181)]
        offered_dates = st.multiselect(
            "Offer up to four dates",
            date_options,
            default=[ss.plan_date] if ss.plan_date in date_options else [],
            max_selections=4,
            format_func=lambda value: format_local_date(
                datetime.combine(value, time.min)
            ),
            key="invite_dates",
        )
        offered_times = st.multiselect(
            "Time choices",
            list(TIME_PRESETS),
            default=[next((label for label, value in TIME_PRESETS.items() if value == ss.start_time), list(TIME_PRESETS)[-1])],
            key="invite_times",
            format_func=lambda value: value,
        )
        activity_options = list(ACTIVITIES[:-1])
        if ss.activity not in activity_options:
            activity_options.append(ss.activity)
        offered_activities = st.multiselect(
            "Activity choices",
            activity_options,
            default=[ss.activity] if ss.activity in activity_options else [],
            key="invite_activities",
            format_func=lambda value: value,
        )
        offered_cuisines = st.multiselect(
            "Food choices",
            CUISINES,
            default=[ss.cuisine] if ss.cuisine in CUISINES else [],
            key="invite_cuisines",
            format_func=lambda value: value,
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
            "Choose at least one date, time, activity, and food option for a flexible invite."
        )
        return
    try:
        invite_url = encode_plan(plan, _base_url())
    except ValueError as exc:
        st.error(str(exc))
        return
    st.code(invite_url, language="text")
    st.link_button(
        "🔗 Open invite",
        invite_url,
        use_container_width=True,
    )
    invite_message = date_plan_message(
        str(plan.get("to", "")),
        display_when,
        ss.activity,
        place,
        maps_url,
    )
    st.link_button(
        "📲 Share invite on WhatsApp",
        whatsapp_url(invite_message + "\n" + invite_url),
        use_container_width=True,
    )
