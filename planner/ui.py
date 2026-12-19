from __future__ import annotations

import inspect
import random
from datetime import date, datetime, time, timedelta
from html import escape
from zoneinfo import ZoneInfo

import streamlit as st

from planner.activities import (
    ACTIVITIES,
    CUISINES,
    INDOOR_ACTIVITIES,
    OUTDOOR_ACTIVITIES,
    TIME_PRESETS,
    activity_season,
    activity_time_valid,
    approximate_sunset,
)
from planner.cats import cartoon_cat_html
from planner.encoding import decode_plan
from planner.links import (
    extract_maps_query,
    forecast_url,
    google_maps_restaurant_url,
)
from planner.messages import format_local_date
from planner.output_screen import render_final
from planner.styles import APP_CSS
from planner.validation import START_BUFFER, local_time_kind, resolve_local, validate_start

TIME_ZONES = [
    "Europe/Berlin", "Europe/London", "Europe/Paris", "Europe/Madrid",
    "America/New_York", "America/Chicago", "America/Los_Angeles",
    "Asia/Tokyo", "Asia/Singapore", "Australia/Sydney", "UTC",
]
TIMEZONE_DEFAULT = "Europe/Berlin"
TOTAL_STEPS = 5
STRETCH = (
    {"width": "stretch"}
    if "width" in inspect.signature(st.button).parameters
    else {"use_container_width": True}
)



def _header(title: str, sub: str, step: int | None) -> None:
    if step:
        paws = "".join(
            f'<span class="{"on" if index < step else "off"}">🐾</span>'
            for index in range(TOTAL_STEPS)
        )
        st.markdown(f'<div class="paws">{paws}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<h1 class="big">{escape(title)}</h1><div class="sub">{escape(sub)}</div>',
        unsafe_allow_html=True,
    )


def _set_stage(ss, stage: int) -> None:
    ss.stage = stage


def _continue_to(ss, next_stage: int) -> None:
    if ss.get("return_to_summary"):
        ss.stage = 5
        del ss["return_to_summary"]
    else:
        ss.stage = next_stage


def _apply_query_state(ss) -> None:
    if ss.get("query_applied"):
        return
    raw = decode_plan(st.query_params)
    ss.query_applied = True
    if not raw:
        ss.mode = "create"
        return
    ss.invite = raw
    ss.mode = "answer" if raw.get("answer") else "recipient"
    ss.stage = 5 if raw.get("answer") else 0
    requested_tz = raw.get("tz", TIMEZONE_DEFAULT)
    ss.tz = requested_tz if requested_tz in TIME_ZONES else TIMEZONE_DEFAULT
    ss.sender_name = raw.get("from", "")
    ss.partner_name = raw.get("to", "")
    ss.sender_email = raw.get("sender_email", "")
    ss.flexible = _is_flexible(raw)
    if ss.mode == "recipient":
        ss.sender_name = ""
        ss.sender_email = ""
    if raw.get("dates"):
        try:
            ss.plan_date = date.fromisoformat(str(raw["dates"][0]))
        except (ValueError, IndexError):
            pass
    if raw.get("times"):
        first_time = str(raw["times"][0])
        try:
            ss.start_time = time.fromisoformat(first_time)
        except ValueError:
            for label, preset in TIME_PRESETS.items():
                if label == first_time and preset is not None:
                    ss.start_time = preset
                    break
    ss.duration_hours = raw.get("hours", 3.0)
    if raw.get("activities"):
        ss.activity = raw["activities"][0]
    if raw.get("cuisines"):
        ss.cuisine = raw["cuisines"][0]
    ss.restaurant = raw.get("restaurant", "")
    ss.address = raw.get("address", "")
    ss.map_link = raw.get("maplink", "")
    ss.search_area = raw.get("area", raw.get("search_area", ""))
    ss.reservation_status = raw.get("reservation", "none")
    ss.budget = raw.get("budget", "€€")
    ss.dietary = raw.get("dietary", [])
    ss.allergies = raw.get("allergies", "")
    ss.mobility = raw.get("mobility", "")
    ss.rain_backup = raw.get("rain_backup", "")
    ss.reservation_reminder = raw.get("reminder") == "true"
    ss.uid = raw.get("uid", "")
    if raw.get("answer"):
        if raw.get("date"):
            try:
                ss.plan_date = date.fromisoformat(str(raw["date"]))
            except ValueError:
                ss.plan_date = datetime.now(ZoneInfo(ss.tz)).date() + timedelta(days=7)
        if raw.get("time"):
            try:
                ss.start_time = time.fromisoformat(str(raw["time"]))
            except ValueError:
                ss.start_time = time(19)
        ss.duration_hours = raw.get("hours", 3.0)
        ss.activity = raw.get("activity", ACTIVITIES[0])
        ss.cuisine = raw.get("cuisine", CUISINES[0])
        ss.restaurant = raw.get("restaurant", "")
        ss.address = raw.get("address", "")
        ss.map_link = raw.get("maplink", "")
        ss.search_area = raw.get("area", raw.get("search_area", ""))
        ss.reservation_status = raw.get("reservation", "none")
        ss.budget = raw.get("budget", "€€")
        ss.dietary = raw.get("dietary", [])
        ss.allergies = raw.get("allergies", "")
        ss.mobility = raw.get("mobility", "")
        ss.rain_backup = raw.get("rain_backup", "")
        ss.reservation_reminder = raw.get("reminder") == "true"
        ss.uid = raw.get("uid", "")
        ss.partner_name = raw.get("to", "")
        ss.partner_email = raw.get("partner_email", "")
        ss.flexible = False


def _guard_state(ss) -> None:
    if not isinstance(ss.get("stage"), int) or ss.stage not in range(6):
        ss.stage = 0
    if ss.get("mode") == "answer":
        return
    if ss.stage >= 2 and not ss.get("plan_date"):
        ss.stage = 1
    if ss.stage >= 3 and not ss.get("start_time"):
        ss.stage = 2
    if ss.stage >= 4 and not ss.get("activity"):
        ss.stage = 3
    if ss.stage >= 5 and not ss.get("cuisine"):
        ss.stage = 4


def _next_saturday(value: date) -> date:
    return value + timedelta(days=(5 - value.weekday()) % 7 or 7)


def _set_timezone_widget() -> str:
    selected = st.selectbox(
        "Time zone",
        TIME_ZONES,
        index=TIME_ZONES.index(
            st.session_state.get("tz", TIMEZONE_DEFAULT)
            if st.session_state.get("tz", TIMEZONE_DEFAULT) in TIME_ZONES
            else TIMEZONE_DEFAULT
        ),
        key="tz",
        help="All date and time details use this time zone.",
    )
    return selected


def _is_flexible(invite: dict) -> bool:
    """A flexible invite is flagged, or simply offers more than one option to pick from."""
    if str(invite.get("flexible", "")).lower() == "true":
        return True
    return any(
        isinstance(invite.get(kind), list) and len(invite[kind]) > 1
        for kind in ("dates", "times", "activities", "cuisines")
    )


def _invitation_choices(ss, kind: str, defaults: list[str]) -> list[str]:
    invite = ss.get("invite", {})
    offered = invite.get(kind)
    if ss.get("mode") == "recipient" and isinstance(offered, list):
        return [str(item) for item in offered]
    return defaults


def _time_choices(ss, day: date, area: str) -> tuple[list[str], dict[str, time | None]]:
    sunset = approximate_sunset(day, *_coordinates(area))
    golden_time = (
        datetime.combine(day, sunset) - timedelta(minutes=30)
    ).time()
    options: dict[str, time | None] = {
        "🥐 Brunch · 11:00": time(11),
        "☕ Afternoon · 15:00": time(15),
        f"🌇 Golden hour · {golden_time:%H:%M}": golden_time,
        "🌙 Dinner · 19:30": time(19, 30),
        "✨ Pick my own": None,
    }
    offered = _invitation_choices(ss, "times", list(options))
    if ss.get("mode") == "recipient" and not offered:
        return [], {}
    parsed: dict[str, time | None] = {}
    labels = []
    for option in offered:
        if option == "🌇 Golden hour":
            label = f"🌇 Golden hour · {golden_time:%H:%M}"
            parsed[label] = golden_time
            labels.append(label)
            continue
        if option in options:
            parsed[option] = options[option]
            labels.append(option)
            continue
        try:
            custom_time = time.fromisoformat(option)
        except ValueError:
            continue
        label = f"{custom_time:%H:%M}"
        parsed[label] = custom_time
        labels.append(label)
    if ss.get("mode") == "recipient":
        return labels, parsed
    return labels or list(options), parsed or options


def _coordinates(area: str) -> tuple[float, float]:
    locations = {
        "berlin": (52.52, 13.405),
        "munich": (48.137, 11.575),
        "münchen": (48.137, 11.575),
        "london": (51.507, -0.128),
        "paris": (48.857, 2.352),
        "new york": (40.713, -74.006),
        "tokyo": (35.676, 139.65),
    }
    lowered = area.lower()
    return next((coords for name, coords in locations.items() if name in lowered), (52.52, 13.405))


def _run_script(script: str) -> None:
    """Run a tiny JS snippet in a hidden iframe (st.iframe, with a fallback for older Streamlit)."""
    if hasattr(st, "iframe"):
        st.iframe(script, height=1)
    else:  # Streamlit < 1.5x has no st.iframe
        import streamlit.components.v1 as components

        components.html(script, height=1)


def _show_no_button(ss) -> None:
    st.button(
        "No 🙀",
        key="no_btn",
        **STRETCH,
    )
    script = """
<script>
(() => {
  const win = window.parent, doc = win.document;
  const reduced = win.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const lines = ['No 🙀','Are you sure? 🥺','Too slow! 😹','Meow-ch…',
    'Pretty please 🐟',"Can't catch me!",'Nope 😼','Try again 🐾'];
  const findButton = () => doc.querySelector('.st-key-no_btn button');
  const surrender = btn => {
    if (!btn || btn.dataset.surrendered) return;
    btn.dataset.surrendered = '1';
    const url = new URL(win.location.href);
    url.searchParams.set('declined', '1');
    const link = doc.createElement('a');
    link.href = url.href;
    link.className = 'cat-decline';
    link.textContent = 'okay, no 💔';
    link.setAttribute('role', 'button');
    btn.replaceWith(link);
    link.focus();
  };
  const arm = () => {
    const btn = findButton();
    if (!btn || btn.dataset.catArmed) return;
    btn.dataset.catArmed = '1';
    let count = 0, last = 0;
    const bump = event => {
      if (event) { event.preventDefault(); event.stopImmediatePropagation(); }
      const now = Date.now();
      if (now - last < 180) return;
      last = now;
      count += 1;
      if (count >= 8) { surrender(btn); return; }
      const p = btn.querySelector('p') || btn;
      p.textContent = lines[count - 1];
      if (reduced) {
        btn.style.transform = `scale(${Math.max(.55, 1 - count * .055)})`;
        btn.style.filter = 'grayscale(.8)';
        return;
      }
      const r = btn.getBoundingClientRect(), pad = 14, clear = 28;
      const yes = doc.querySelector('.st-key-yes_btn button');
      const yr = yes ? yes.getBoundingClientRect() : null;
      const overlapsYes = (px, py) => yr && px < yr.right + clear && px + r.width > yr.left - clear
        && py < yr.bottom + clear && py + r.height > yr.top - clear;
      let x, y, tries = 0;
      do {
        x = pad + Math.random() * Math.max(1, win.innerWidth - r.width - 2 * pad);
        y = pad + Math.random() * Math.max(1, win.innerHeight - r.height - 2 * pad);
      } while (overlapsYes(x, y) && ++tries < 60);
      if (overlapsYes(x, y)) { x = pad; y = Math.max(pad, win.innerHeight - r.height - pad); }
      Object.assign(btn.style, {position:'fixed', zIndex:99999, left:x+'px', top:y+'px',
        width:r.width+'px', transition:'left .22s ease-out, top .22s ease-out'});
    };
    btn.addEventListener('pointerenter', bump, true);
    btn.addEventListener('pointerdown', bump, true);
    btn.addEventListener('click', bump, true);
    btn.addEventListener('keydown', event => {
      if (event.key === 'Enter' || event.key === ' ') bump(event);
    }, true);
    if (!win.__catDateMousemoveBound) {
      win.__catDateMousemoveBound = true;
      doc.addEventListener('mousemove', event => {
        const current = findButton();
        if (!current || current.dataset.surrendered || reduced) return;
        const r = current.getBoundingClientRect();
        if (Math.hypot(event.clientX-r.left-r.width/2, event.clientY-r.top-r.height/2) < 85)
          current.dispatchEvent(new win.PointerEvent('pointerenter', {bubbles:true}));
      });
    }
  };
  if (!win.__catDateNoObserver) {
    win.__catDateNoObserver = new MutationObserver(arm);
    win.__catDateNoObserver.observe(doc.body, {childList:true, subtree:true});
  }
  arm();
})();
</script>
"""
    _run_script(script)


def _clear_plan_keep_timezone(ss) -> None:
    keep_tz = ss.get("tz", TIMEZONE_DEFAULT)
    for key in list(ss.keys()):
        del ss[key]
    ss.tz = keep_tz
    ss.stage = 0
    ss.mode = "create"
    ss.query_applied = True


def _decline_screen(ss) -> None:
    _header(
        "Maybe another time 💔",
        "Thanks for being honest. No pressure, ever.",
        None,
    )
    st.markdown(cartoon_cat_html("maybe another time"), unsafe_allow_html=True)
    if st.button("Start over", type="primary"):
        _clear_plan_keep_timezone(ss)
        st.query_params.clear()
        st.rerun()


def _render_ask(ss) -> None:
    invite = ss.get("invite", {})
    sender = str(invite.get("from", ""))
    recipient = str(invite.get("to", ""))
    title = (
        f"{sender} asks: will you go on a date? 🥺" if sender else "Will you go on a date with me? 🥺"
    )
    sub = "(there is only one right answer)"
    if recipient and ss.get("mode") == "recipient":
        sub = f"Hi {recipient}! {sub}"
    _header(title, sub, None)
    st.markdown(cartoon_cat_html("will you go on a date with me?"), unsafe_allow_html=True)
    yes, no = st.columns(2)
    if yes.button("Yes! 💖", type="primary", key="yes_btn", **STRETCH):
        if ss.get("mode") == "recipient" and not _is_flexible(ss.get("invite", {})):
            ss.stage = 5
        else:
            ss.stage = 1
        st.rerun()
    with no:
        _show_no_button(ss)
    a, b, c = st.columns(3)
    with a:
        st.markdown(cartoon_cat_html("i will share my tuna", 300), unsafe_allow_html=True)
    with b:
        st.markdown(cartoon_cat_html("pls say yes", 300), unsafe_allow_html=True)
    with c:
        st.markdown(cartoon_cat_html("i did my best", 300), unsafe_allow_html=True)


def _render_date(ss) -> None:
    _header("Yay!! 🎉 Which day?",
            "pick a day, hooman", 1)
    st.markdown(cartoon_cat_html("she said yes!!"), unsafe_allow_html=True)
    _set_timezone_widget()
    now_local = datetime.now(ZoneInfo(ss.tz))
    today = now_local.date()
    default = ss.get("plan_date") or _next_saturday(today)
    offered = _invitation_choices(ss, "dates", [])
    if ss.get("mode") == "recipient" and isinstance(ss.get("invite", {}).get("dates"), list):
        valid = []
        for value in offered[:4]:
            try:
                parsed = date.fromisoformat(value)
            except ValueError:
                continue
            if parsed >= today:
                valid.append(parsed)
        if not valid:
            st.error(
                "This invite has no upcoming date options. Ask the sender for a new invite."
            )
            if st.button("← Back"):
                ss.stage = 0
                st.rerun()
            return
        ss.plan_date = st.radio(
            "Choose a date",
            valid,
            index=valid.index(default) if default in valid else 0,
            format_func=lambda value: format_local_date(datetime.combine(value, time.min)),
            key="offered_date",
        )
    else:
        ss.plan_date = st.date_input(
            "Date",
            value=max(default, today),
            key="date_input",
        )
    st.caption(f"{format_local_date(datetime.combine(ss.plan_date, time.min))} 🐾")
    in_past = ss.plan_date < today
    if in_past:
        st.error("That day has already passed. Pick today or a later date.")
    if st.button("Next 🐾", type="primary", disabled=in_past):
        _continue_to(ss, 2)
        st.rerun()
    if st.button("← Back"):
        ss.stage = 0
        st.rerun()


def _render_time(ss) -> None:
    _header("What time? ⏰",
            "i nap at 3, just saying", 2)
    st.markdown(cartoon_cat_html("what time? i nap at 3"), unsafe_allow_html=True)
    _set_timezone_widget()
    zone = ZoneInfo(ss.tz)
    now_local = datetime.now(zone)
    plan_date = ss.get("plan_date", _next_saturday(now_local.date()))
    labels, choices = _time_choices(ss, plan_date, ss.get("search_area", ""))
    if not labels:
        st.error(
            "This invite has no time options. Ask the sender for a new invite."
        )
        if st.button("← Back"):
            ss.stage = 1
            st.rerun()
        return
    preferred_time = ss.get("start_time")
    default_index = next(
        (index for index, label in enumerate(labels) if choices[label] == preferred_time),
        0,
    )
    if ss.get("time_choice") not in labels:
        ss.time_choice = labels[default_index]
    selected = st.radio(
        "Choose a time",
        labels,
        key="time_choice",
    )
    preset = choices[selected]
    if preset is None:
        preset = st.time_input(
            "Start time",
            value=ss.get("custom_time", preferred_time or time(19)),
            step=900,
            key="custom_time",
        )
    ss.start_time = preset
    ss.duration_hours = st.slider(
        "Duration (hours)",
        1.0,
        8.0,
        float(ss.get("duration_hours", 3.0)),
        0.5,
        key="duration_hours_input",
    )
    naive_start = datetime.combine(plan_date, ss.start_time)
    kind = local_time_kind(naive_start, zone)
    resolved = resolve_local(naive_start, zone)
    if kind == "gap":
        st.warning(
            f"{naive_start:%H:%M} does not exist due to daylight saving; using {resolved:%H:%M}."
        )
    elif kind == "ambiguous":
        st.info("This time occurs twice; the earlier occurrence will be used.")
    st.caption("Golden hour uses an approximate sunset for the search area; Berlin is used when the area is unknown.")
    if st.button("Next 🐾", type="primary"):
        if not validate_start(resolved, now_local):
            earliest = now_local + START_BUFFER
            st.error(
                f"Choose a start later than {earliest:%A, %d %B %Y at %H:%M %Z}."
            )
        else:
            _continue_to(ss, 3)
            st.rerun()
    if st.button("← Back"):
        ss.stage = 1
        st.rerun()


def _render_activity(ss) -> None:
    _header("What shall we do? 🎡",
            "zoomies are not an option", 3)
    st.markdown(cartoon_cat_html("what shall we do?"), unsafe_allow_html=True)
    plan_date = ss.plan_date
    current_time = ss.start_time
    available, disabled = [], []
    for activity in ACTIVITIES[:-1]:
        season_ok, reason = activity_season(activity, plan_date)
        time_ok = activity_time_valid(activity, current_time)
        if season_ok and time_ok:
            available.append(activity)
        else:
            disabled.append((activity, reason or "not suitable at this time"))
    st.caption(
        "Unavailable for the chosen season/time: "
        + "; ".join(
            f"{activity} ({reason})"
            for activity, reason in disabled
        )
        if disabled
        else "All activities fit this date and time."
    )
    offered = _invitation_choices(ss, "activities", available)
    choices = [item for item in offered if item in available or item not in ACTIVITIES]
    if ss.get("mode") != "recipient":
        choices = choices or available
        choices.append(ACTIVITIES[-1])
    if not choices:
        st.error(
            "No offered activity fits this date and time. Go back or ask for a revised invite."
        )
        if st.button("← Back"):
            _continue_to(ss, 2)
            st.rerun()
        return
    if st.button("🎲 Surprise me"):
        ss.activity = random.choice(choices)
    ss.activity = st.radio(
        "Activity",
        choices,
        index=choices.index(ss.get("activity")) if ss.get("activity") in choices else 0,
        key="activity_choice",
    )
    if ss.activity == ACTIVITIES[-1]:
        ss.activity_custom = st.text_input(
            "Your idea",
            value=ss.get("activity_custom", ""),
            key="activity_custom_input",
            max_chars=200,
        ).strip()
        ss.activity = ss.activity_custom or "Surprise activity"
    if st.button("Next 🐾", type="primary"):
        _continue_to(ss, 4)
        st.rerun()
    if st.button("← Back"):
        _continue_to(ss, 2)
        st.rerun()


def _render_food(ss) -> None:
    _header("Where do we eat? 🍽️",
            "snacks. very important.", 4)
    st.markdown(cartoon_cat_html("snacks. important."), unsafe_allow_html=True)
    cooking_activity = "Cook together" in ss.activity
    food_label = "Snacks after? (optional)" if (
        "Cat café" in ss.activity or "Picnic" in ss.activity
    ) else "Craving"
    cuisines = _invitation_choices(ss, "cuisines", CUISINES)
    if ss.get("mode") == "recipient" and not cuisines:
        st.error(
            "This invite has no food options. Ask the sender for a new invite."
        )
        if st.button("← Back"):
            _continue_to(ss, 3)
            st.rerun()
        return
    ss.cuisine = st.radio(
        food_label,
        cuisines if cuisines else CUISINES,
        index=(cuisines.index(ss.get("cuisine")) if ss.get("cuisine") in cuisines else 0),
        key="cuisine_choice",
    )
    cooking = cooking_activity or "Cook at home" in ss.cuisine
    if cooking:
        ss.at_home = True
        ss.shopping_list = st.text_area(
            "Shopping list / who cooks",
            value=ss.get("shopping_list", ""),
            key="shopping_list_input",
            max_chars=500,
        )
        ss.address = st.text_input(
            "Location (default: at home)",
            value=ss.get("address", "At home"),
            key="restaurant_addr",
            max_chars=200,
        ).strip()
        ss.restaurant = ""
        ss.map_link = ""
        ss.search_area = ""
        ss.reservation_status = "none"
    else:
        ss.at_home = False
        ss.search_area = st.text_input(
            "Search restaurants near",
            placeholder="Address, neighborhood, or city",
            value=ss.get("search_area", ""),
            key="restaurant_search_area",
            max_chars=200,
        ).strip()
        ss.budget = st.select_slider(
            "Budget per person",
            options=["€", "€€", "€€€"],
            value=ss.get("budget", "€€"),
            key="budget_input",
        )
        ss.dietary = st.multiselect(
            "Dietary needs",
            ["vegetarian", "vegan", "halal", "gluten-free"],
            default=ss.get("dietary", []),
            key="dietary_input",
        )
        ss.allergies = st.text_input(
            "Allergies (optional)",
            value=ss.get("allergies", ""),
            key="allergies_input",
            max_chars=200,
        ).strip()
        ss.mobility = st.text_input(
            "Mobility / travel note",
            value=ss.get("mobility", ""),
            key="mobility_input",
            max_chars=200,
        ).strip()
        ss.min_rating = st.selectbox(
            "Minimum rating (suggestion)",
            ["Any", "3.5+", "4.0+", "4.5+"],
            key="restaurant_min_rating",
        )
        ss.map_link = st.text_input(
            "Google Maps link (optional)",
            value=ss.get("map_link", ""),
            key="map_link_input",
            max_chars=500,
        ).strip()
        ss.restaurant = st.text_input(
            "Restaurant name",
            placeholder="Leave empty if we'll decide later",
            value=ss.get("restaurant", ""),
            key="restaurant_name",
            max_chars=200,
        ).strip()
        ss.address = st.text_input(
            "Address (optional)",
            value=ss.get("address", ""),
            key="restaurant_addr",
            max_chars=200,
        ).strip()
        if "reserved_cb" in ss and "reservation_migrated" not in ss:
            ss.reservation_status = "planned" if ss.pop("reserved_cb") else "none"
            ss.reservation_migrated = True
        ss.reservation_status = st.selectbox(
            "Reservation",
            ["none", "planned", "booked"],
            format_func=lambda value: {
                "none": "No reservation needed",
                "planned": "I'll reserve a table 📞",
                "booked": "Table already reserved ✅",
            }[value],
            index=["none", "planned", "booked"].index(ss.get("reservation_status", "none")),
            key="reservation_status_input",
        )
        if ss.search_area:
            link = google_maps_restaurant_url(
                ss.cuisine,
                ss.search_area,
                ss.min_rating,
                [],
                ss.dietary,
                ss.budget,
            )
            st.link_button(
                "🗺️ Find restaurants on Google Maps",
                link,
                use_container_width=True,
            )
            st.caption(
                "Rating and budget preferences are query suggestions, not guaranteed strict filters."
            )
        if ss.map_link:
            if not extract_maps_query(ss.map_link):
                st.error("Enter a valid Google Maps link.")
            else:
                st.caption(f"Place from link: {extract_maps_query(ss.map_link)}")
        ss.outdoor = any(term in ss.activity for term in OUTDOOR_ACTIVITIES)
        if ss.outdoor and (ss.plan_date - datetime.now(ZoneInfo(ss.tz)).date()).days <= 14:
            ss.forecast_url = forecast_url(ss.search_area or "Berlin")
            ss.rain_backup = st.selectbox(
                "Rain backup (indoor)",
                [""] + INDOOR_ACTIVITIES,
                key="rain_backup_input",
            )
        else:
            ss.rain_backup = ""
    if st.button("Almost done 🐾", type="primary"):
        _continue_to(ss, 5)
        st.rerun()
    if st.button("← Back"):
        _continue_to(ss, 3)
        st.rerun()


def run() -> None:
    st.set_page_config(page_title="Date? 🐾", page_icon="🐱", layout="wide")
    st.markdown(f"<style>{APP_CSS}</style>", unsafe_allow_html=True)
    ss = st.session_state
    ss.setdefault("stage", 0)
    ss.setdefault("tz", TIMEZONE_DEFAULT)
    if "reserved_cb" in ss and "reservation_status" not in ss:
        ss.reservation_status = "planned" if ss.pop("reserved_cb") else "none"
        ss.reservation_migrated = True
    ss.setdefault("reservation_status", "none")
    _apply_query_state(ss)
    ss.lang = "en"
    _guard_state(ss)
    if "stage" not in ss:
        ss.stage = 0

    if st.query_params.get("declined") == "1":
        _decline_screen(ss)
        return
    if ss.stage == 0:
        _render_ask(ss)
    elif ss.stage == 1:
        _render_date(ss)
    elif ss.stage == 2:
        _render_time(ss)
    elif ss.stage == 3:
        _render_activity(ss)
    elif ss.stage == 4:
        _render_food(ss)
    else:
        render_final(ss)
