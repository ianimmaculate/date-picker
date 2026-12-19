from __future__ import annotations

import inspect
import random
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import streamlit as st
import streamlit.components.v1 as components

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
from planner.localization import localize_label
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
from html import escape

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


def _t(en: str, de: str, lang: str) -> str:
    return de if lang == "de" else en


def _header(title: str, sub: str, step: int | None, lang: str) -> None:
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
    requested_lang = str(st.query_params.get("lang", raw.get("lang", "")))
    if requested_lang in {"de", "en"}:
        ss.lang = requested_lang
    else:
        ss.lang = "de" if ss.get("tz", TIMEZONE_DEFAULT) == TIMEZONE_DEFAULT else "en"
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
    ss.flexible = raw.get("flexible") == "true"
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
        _t("Time zone", "Zeitzone", st.session_state.lang),
        TIME_ZONES,
        index=TIME_ZONES.index(
            st.session_state.get("tz", TIMEZONE_DEFAULT)
            if st.session_state.get("tz", TIMEZONE_DEFAULT) in TIME_ZONES
            else TIMEZONE_DEFAULT
        ),
        key="tz",
        help=_t(
            "All date and time details use this time zone.",
            "Alle Datums- und Zeitangaben verwenden diese Zeitzone.",
            st.session_state.lang,
        ),
    )
    return selected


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


def _show_no_button(ss, lang: str) -> None:
    st.button(
        _t("No 🙀", "Nein 🙀", lang),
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
      const r = btn.getBoundingClientRect(), pad = 14;
      const x = pad + Math.random() * Math.max(1, win.innerWidth - r.width - 2 * pad);
      const y = pad + Math.random() * Math.max(1, win.innerHeight - r.height - 2 * pad);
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
    components.html(script, height=1)


def _clear_plan_keep_timezone(ss) -> None:
    keep_tz = ss.get("tz", TIMEZONE_DEFAULT)
    for key in list(ss.keys()):
        del ss[key]
    ss.tz = keep_tz
    ss.stage = 0
    ss.mode = "create"
    ss.query_applied = True


def _decline_screen(ss, lang: str) -> None:
    _header(
        _t("Maybe another time 💔", "Vielleicht ein anderes Mal 💔", lang),
        _t("Thanks for being honest. No pressure, ever.", "Danke für deine Ehrlichkeit. Ganz ohne Druck.", lang),
        None,
        lang,
    )
    st.markdown(cartoon_cat_html(_t("maybe another time", "vielleicht ein andermal", lang)), unsafe_allow_html=True)
    if st.button(_t("Start over", "Neu starten", lang), type="primary"):
        _clear_plan_keep_timezone(ss)
        st.query_params.clear()
        st.rerun()


def _render_ask(ss, lang: str) -> None:
    invite = ss.get("invite", {})
    sender = str(invite.get("from", ""))
    title = (
        f"{sender} asks: will you go on a date? 🥺"
        if sender and lang == "en"
        else f"{sender} fragt: Möchtest du mit mir ausgehen? 🥺"
        if sender
        else _t("Will you go on a date with me? 🥺", "Möchtest du mit mir ausgehen? 🥺", lang)
    )
    _header(title, _t("(there is only one right answer)", "(es gibt nur eine richtige Antwort)", lang), None, lang)
    st.markdown(cartoon_cat_html(_t("will you go on a date with me?", "Möchtest du mit mir ausgehen?", lang)), unsafe_allow_html=True)
    yes, no = st.columns(2)
    if yes.button(_t("Yes! 💖", "Ja! 💖", lang), type="primary", key="yes_btn", **STRETCH):
        if ss.get("mode") == "recipient" and not ss.get("invite", {}).get("flexible") == "true":
            ss.stage = 5
        else:
            ss.stage = 1
        st.rerun()
    with no:
        _show_no_button(ss, lang)
    a, b, c = st.columns(3)
    with a:
        st.markdown(cartoon_cat_html(_t("i will share my tuna", "ich teile meinen Thunfisch", lang), 300), unsafe_allow_html=True)
    with b:
        st.markdown(cartoon_cat_html(_t("pls say yes", "bitte sag ja", lang), 300), unsafe_allow_html=True)
    with c:
        st.markdown(cartoon_cat_html(_t("i did my best", "ich hab mein Bestes gegeben", lang), 300), unsafe_allow_html=True)


def _render_date(ss, lang: str) -> None:
    _header(_t("Yay!! 🎉 Which day?", "Juhu!! 🎉 Welcher Tag?", lang),
            _t("pick a day, hooman", "such dir einen Tag aus", lang), 1, lang)
    st.markdown(cartoon_cat_html(_t("she said yes!!", "sie hat ja gesagt!!", lang)), unsafe_allow_html=True)
    _set_timezone_widget()
    now_local = datetime.now(ZoneInfo(ss.tz))
    today = now_local.date()
    default = ss.get("plan_date") or _next_saturday(today)
    if ss.get("date_input") and ss.date_input < today:
        ss.date_input = today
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
                _t(
                    "This invite has no upcoming date options. Ask the sender for a new invite.",
                    "Diese Einladung enthält keine zukünftigen Termine. Bitte den Absender um eine neue Einladung.",
                    lang,
                )
            )
            if st.button(_t("← Back", "← Zurück", lang)):
                ss.stage = 0
                st.rerun()
            return
        ss.plan_date = st.radio(
            _t("Choose a date", "Datum wählen", lang),
            valid,
            index=valid.index(default) if default in valid else 0,
            format_func=lambda value: format_local_date(datetime.combine(value, time.min), lang),
            key="offered_date",
        )
    else:
        ss.plan_date = st.date_input(
            _t("Date", "Datum", lang),
            value=max(default, today),
            min_value=today,
            key="date_input",
        )
    st.caption(f"{format_local_date(datetime.combine(ss.plan_date, time.min), lang)} 🐾")
    if st.button(_t("Next 🐾", "Weiter 🐾", lang), type="primary"):
        _continue_to(ss, 2)
        st.rerun()
    if st.button(_t("← Back", "← Zurück", lang)):
        ss.stage = 0
        st.rerun()


def _render_time(ss, lang: str) -> None:
    _header(_t("What time? ⏰", "Um wie viel Uhr? ⏰", lang),
            _t("i nap at 3, just saying", "um 3 mache ich ein Nickerchen", lang), 2, lang)
    st.markdown(cartoon_cat_html(_t("what time? i nap at 3", "wann? ich schlafe um 3", lang)), unsafe_allow_html=True)
    _set_timezone_widget()
    zone = ZoneInfo(ss.tz)
    now_local = datetime.now(zone)
    plan_date = ss.get("plan_date", _next_saturday(now_local.date()))
    labels, choices = _time_choices(ss, plan_date, ss.get("search_area", ""))
    if not labels:
        st.error(
            _t(
                "This invite has no time options. Ask the sender for a new invite.",
                "Diese Einladung enthält keine Uhrzeitoptionen. Bitte den Absender um eine neue Einladung.",
                lang,
            )
        )
        if st.button(_t("← Back", "← Zurück", lang)):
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
        _t("Choose a time", "Uhrzeit wählen", lang),
        labels,
        index=default_index,
        key="time_choice",
        format_func=lambda value: localize_label(value, lang),
    )
    preset = choices[selected]
    if preset is None:
        preset = st.time_input(
            _t("Start time", "Startzeit", lang),
            value=ss.get("custom_time", preferred_time or time(19)),
            step=900,
            key="custom_time",
        )
    ss.start_time = preset
    ss.duration_hours = st.slider(
        _t("Duration (hours)", "Dauer (Stunden)", lang),
        1.0,
        8.0,
        float(ss.get("duration_hours", 3.0)),
        0.5,
        key="duration_hours",
    )
    naive_start = datetime.combine(plan_date, ss.start_time)
    kind = local_time_kind(naive_start, zone)
    resolved = resolve_local(naive_start, zone)
    if kind == "gap":
        st.warning(
            _t(
                f"{naive_start:%H:%M} does not exist due to daylight saving; using {resolved:%H:%M}.",
                f"{naive_start:%H:%M} existiert wegen der Zeitumstellung nicht; verwendet wird {resolved:%H:%M}.",
                lang,
            )
        )
    elif kind == "ambiguous":
        st.info(_t("This time occurs twice; the earlier occurrence will be used.",
                   "Diese Uhrzeit kommt zweimal vor; die frühere wird verwendet.", lang))
    st.caption(_t(
        "Golden hour uses an approximate sunset for the search area; Berlin is used when the area is unknown.",
        "Die goldene Stunde nutzt einen ungefähren Sonnenuntergang für den Suchort; ohne Ort wird Berlin verwendet.",
        lang,
    ))
    if st.button(_t("Next 🐾", "Weiter 🐾", lang), type="primary"):
        if not validate_start(resolved, now_local):
            earliest = now_local + START_BUFFER
            st.error(
                _t(
                    f"Choose a start later than {earliest:%A, %d %B %Y at %H:%M %Z}.",
                    f"Bitte wähle einen späteren Beginn als {earliest:%A, %d. %B %Y um %H:%M %Z}.",
                    lang,
                )
            )
        else:
            _continue_to(ss, 3)
            st.rerun()
    if st.button(_t("← Back", "← Zurück", lang)):
        ss.stage = 1
        st.rerun()


def _render_activity(ss, lang: str) -> None:
    _header(_t("What shall we do? 🎡", "Was machen wir? 🎡", lang),
            _t("zoomies are not an option", "Katzen-Zoomies sind keine Option", lang), 3, lang)
    st.markdown(cartoon_cat_html(_t("what shall we do?", "was machen wir?", lang)), unsafe_allow_html=True)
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
        _t("Unavailable for the chosen season/time: ", "Für die gewählte Jahreszeit/Uhrzeit nicht verfügbar: ", lang)
        + "; ".join(
            f"{localize_label(activity, lang)} ({localize_label(reason, lang)})"
            for activity, reason in disabled
        )
        if disabled
        else _t("All activities fit this date and time.", "Alle Aktivitäten passen zu Datum und Uhrzeit.", lang)
    )
    offered = _invitation_choices(ss, "activities", available)
    choices = [item for item in offered if item in available or item not in ACTIVITIES]
    if ss.get("mode") != "recipient":
        choices = choices or available
        choices.append(ACTIVITIES[-1])
    if not choices:
        st.error(
            _t(
                "No offered activity fits this date and time. Go back or ask for a revised invite.",
                "Keine angebotene Aktivität passt zu Datum und Uhrzeit. Gehe zurück oder bitte um eine neue Einladung.",
                lang,
            )
        )
        if st.button(_t("← Back", "← Zurück", lang)):
            _continue_to(ss, 2)
            st.rerun()
        return
    if st.button(_t("🎲 Surprise me", "🎲 Überrasche mich", lang)):
        ss.activity = random.choice(choices)
    ss.activity = st.radio(
        _t("Activity", "Aktivität", lang),
        choices,
        index=choices.index(ss.get("activity")) if ss.get("activity") in choices else 0,
        key="activity_choice",
        format_func=lambda value: localize_label(value, lang),
    )
    if ss.activity == ACTIVITIES[-1]:
        ss.activity_custom = st.text_input(
            _t("Your idea", "Deine Idee", lang),
            value=ss.get("activity_custom", ""),
            key="activity_custom",
            max_chars=200,
        ).strip()
        ss.activity = ss.activity_custom or _t("Surprise activity", "Überraschungsaktivität", lang)
    if st.button(_t("Next 🐾", "Weiter 🐾", lang), type="primary"):
        _continue_to(ss, 4)
        st.rerun()
    if st.button(_t("← Back", "← Zurück", lang)):
        _continue_to(ss, 2)
        st.rerun()


def _render_food(ss, lang: str) -> None:
    _header(_t("Where do we eat? 🍽️", "Wo essen wir? 🍽️", lang),
            _t("snacks. very important.", "Snacks sind sehr wichtig.", lang), 4, lang)
    st.markdown(cartoon_cat_html(_t("snacks. important.", "Snacks. Wichtig.", lang)), unsafe_allow_html=True)
    cooking = "Cook together" in ss.activity or "Cook at home" in ss.get("cuisine", "")
    food_label = _t("Snacks after? (optional)", "Noch Snacks danach? (optional)", lang) if (
        "Cat café" in ss.activity or "Picnic" in ss.activity
    ) else _t("Craving", "Worauf hast du Lust?", lang)
    cuisines = _invitation_choices(ss, "cuisines", CUISINES)
    if ss.get("mode") == "recipient" and not cuisines:
        st.error(
            _t(
                "This invite has no food options. Ask the sender for a new invite.",
                "Diese Einladung enthält keine Essensoptionen. Bitte den Absender um eine neue Einladung.",
                lang,
            )
        )
        if st.button(_t("← Back", "← Zurück", lang)):
            _continue_to(ss, 3)
            st.rerun()
        return
    ss.cuisine = st.radio(
        food_label,
        cuisines if cuisines else CUISINES,
        index=(cuisines.index(ss.get("cuisine")) if ss.get("cuisine") in cuisines else 0),
        key="cuisine_choice",
        format_func=lambda value: localize_label(value, lang),
    )
    if cooking:
        ss.at_home = True
        ss.shopping_list = st.text_area(
            _t("Shopping list / who cooks", "Einkaufsliste / Wer kocht?", lang),
            value=ss.get("shopping_list", ""),
            key="shopping_list",
            max_chars=500,
        )
        ss.address = st.text_input(
            _t("Location (default: at home)", "Ort (Standard: zu Hause)", lang),
            value=ss.get("address", _t("At home", "Zu Hause", lang)),
            key="restaurant_addr",
            max_chars=200,
        ).strip()
        ss.restaurant = ""
        ss.map_link = ""
        ss.reservation_status = "none"
    else:
        ss.at_home = False
        ss.search_area = st.text_input(
            _t("Search restaurants near", "Restaurants in der Nähe suchen", lang),
            placeholder=_t("Address, neighborhood, or city", "Adresse, Viertel oder Stadt", lang),
            value=ss.get("search_area", ""),
            key="restaurant_search_area",
            max_chars=200,
        ).strip()
        ss.budget = st.select_slider(
            _t("Budget per person", "Budget pro Person", lang),
            options=["€", "€€", "€€€"],
            value=ss.get("budget", "€€"),
            key="budget",
        )
        ss.dietary = st.multiselect(
            _t("Dietary needs", "Ernährungsweise", lang),
            ["vegetarian", "vegan", "halal", "gluten-free"],
            default=ss.get("dietary", []),
            key="dietary",
            format_func=lambda value: localize_label(value, lang),
        )
        ss.allergies = st.text_input(
            _t("Allergies (optional)", "Allergien (optional)", lang),
            value=ss.get("allergies", ""),
            key="allergies",
            max_chars=200,
        ).strip()
        ss.mobility = st.text_input(
            _t("Mobility / travel note", "Mobilität / Anreise", lang),
            value=ss.get("mobility", ""),
            key="mobility",
            max_chars=200,
        ).strip()
        ss.min_rating = st.selectbox(
            _t("Minimum rating (suggestion)", "Mindestbewertung (Vorschlag)", lang),
            ["Any", "3.5+", "4.0+", "4.5+"],
            key="restaurant_min_rating",
        )
        ss.map_link = st.text_input(
            _t("Google Maps link (optional)", "Google-Maps-Link (optional)", lang),
            value=ss.get("map_link", ""),
            key="map_link_input",
            max_chars=500,
        ).strip()
        ss.restaurant = st.text_input(
            _t("Restaurant name", "Restaurantname", lang),
            placeholder=_t("Leave empty if we'll decide later", "Leer lassen, wenn wir später entscheiden", lang),
            value=ss.get("restaurant", ""),
            key="restaurant_name",
            max_chars=200,
        ).strip()
        ss.address = st.text_input(
            _t("Address (optional)", "Adresse (optional)", lang),
            value=ss.get("address", ""),
            key="restaurant_addr",
            max_chars=200,
        ).strip()
        if "reserved_cb" in ss and "reservation_migrated" not in ss:
            ss.reservation_status = "planned" if ss.pop("reserved_cb") else "none"
            ss.reservation_migrated = True
        ss.reservation_status = st.selectbox(
            _t("Reservation", "Reservierung", lang),
            ["none", "planned", "booked"],
            format_func=lambda value: {
                "none": _t("No reservation needed", "Keine Reservierung nötig", lang),
                "planned": _t("I'll reserve a table 📞", "Ich reserviere einen Tisch 📞", lang),
                "booked": _t("Table already reserved ✅", "Tisch bereits reserviert ✅", lang),
            }[value],
            key="reservation_status",
        )
        if "reserved_cb" in ss and "reservation_status" not in ss:
            ss.reservation_status = "planned" if ss.pop("reserved_cb") else "none"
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
                _t("🗺️ Find restaurants on Google Maps", "🗺️ Restaurants auf Google Maps finden", lang),
                link,
                use_container_width=True,
            )
            st.caption(
                _t(
                    "Rating and budget preferences are query suggestions, not guaranteed strict filters.",
                    "Bewertung und Budget sind Suchvorschläge, keine garantierten Filter.",
                    lang,
                )
            )
        if ss.map_link:
            if not extract_maps_query(ss.map_link):
                st.error(_t("Enter a valid Google Maps link.", "Bitte einen gültigen Google-Maps-Link eingeben.", lang))
            else:
                st.caption(_t(f"Place from link: {extract_maps_query(ss.map_link)}",
                              f"Ort aus dem Link: {extract_maps_query(ss.map_link)}", lang))
        ss.outdoor = any(term in ss.activity for term in OUTDOOR_ACTIVITIES)
        if ss.outdoor and (ss.plan_date - datetime.now(ZoneInfo(ss.tz)).date()).days <= 14:
            ss.forecast_url = forecast_url(ss.search_area or "Berlin")
            ss.rain_backup = st.selectbox(
                _t("Rain backup (indoor)", "Regen-Alternative (drinnen)", lang),
                [""] + INDOOR_ACTIVITIES,
                key="rain_backup",
                format_func=lambda value: localize_label(value, lang),
            )
        else:
            ss.rain_backup = ""
    if st.button(_t("Almost done 🐾", "Fast geschafft 🐾", lang), type="primary"):
        _continue_to(ss, 5)
        st.rerun()
    if st.button(_t("← Back", "← Zurück", lang)):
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
    ss.setdefault("lang", "de" if ss.tz == TIMEZONE_DEFAULT else "en")
    _guard_state(ss)
    if "stage" not in ss:
        ss.stage = 0

    st.selectbox(
        "Language / Sprache",
        ["English", "Deutsch"],
        index=0 if ss.lang == "en" else 1,
        key="language_select",
        on_change=lambda: setattr(ss, "lang", "en" if ss.language_select == "English" else "de"),
    )
    lang = ss.lang
    if st.query_params.get("declined") == "1":
        _decline_screen(ss, lang)
        return
    if ss.stage == 0:
        _render_ask(ss, lang)
    elif ss.stage == 1:
        _render_date(ss, lang)
    elif ss.stage == 2:
        _render_time(ss, lang)
    elif ss.stage == 3:
        _render_activity(ss, lang)
    elif ss.stage == 4:
        _render_food(ss, lang)
    else:
        render_final(ss, lang)
