"""
🐾 Cat Date Planner — a Streamlit app that asks someone on a date
(and does not accept "no" for an answer).

Run:
    pip install "streamlit>=1.40"
    streamlit run app.py

Cat memes come live from https://cataas.com (needs an internet connection).
"""

import random
import uuid
import zlib
from datetime import date, datetime, time, timedelta, timezone
from urllib.parse import quote
from zoneinfo import ZoneInfo

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Date? 🐾", page_icon="🐱", layout="centered")

# ───────────────────────── Palette & styling ─────────────────────────
# Blush #FFE3EC · Strawberry #FF5C8A · Tuxedo #2B2233 · Lilac #CDB4FF
# Mint #B8F2E6 · Butter #FFE9A8
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&family=Caveat:wght@600&display=swap');

html, body, .stApp, [class*="st-"], button, input, textarea {
    font-family: 'Fredoka', system-ui, sans-serif;
}
.stApp {
    background:
        radial-gradient(circle at 12% 8%, #CDB4FF55 0, transparent 38%),
        radial-gradient(circle at 90% 85%, #B8F2E688 0, transparent 40%),
        #FFE3EC;
    color: #2B2233;
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 680px; padding-top: 2.2rem; }

h1.big {
    font-size: 2.6rem; line-height: 1.1; text-align: center;
    color: #2B2233; margin: .2rem 0 .4rem; font-weight: 700;
}
.sub {
    font-family: 'Caveat', cursive; font-size: 1.7rem; text-align: center;
    color: #FF5C8A; margin-bottom: 1rem;
}
.paws { text-align: center; letter-spacing: .35rem; font-size: 1.3rem; margin-bottom: .6rem; }
.paws .off { opacity: .22; filter: grayscale(1); }

.stMarkdown img {
    border-radius: 22px; border: 5px solid #fff;
    box-shadow: 0 8px 0 #2B22331a; margin: .4rem 0 1rem;
}

/* buttons */
.stButton > button, .stDownloadButton > button, .stLinkButton > a {
    border-radius: 999px; border: 3px solid #2B2233; background: #fff; color: #2B2233;
    font-weight: 600; padding: .55rem 1.5rem; box-shadow: 0 5px 0 #2B2233;
    transition: transform .08s ease, box-shadow .08s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover {
    border-color: #2B2233; color: #2B2233; background: #FFE9A8;
}
.stButton > button:active, .stDownloadButton > button:active {
    transform: translateY(4px); box-shadow: 0 1px 0 #2B2233;
}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
    background: #FF5C8A; color: #fff; border-color: #2B2233;
}
.stButton > button[kind="primary"]:hover { background: #ff7aa0; color: #fff; }
.st-key-yes_btn button { font-size: 1.4rem; transform-origin: center; transition: transform .25s ease; }

/* inputs */
.stTextInput input, .stDateInput input, .stTimeInput input, .stTextArea textarea {
    border-radius: 16px;
}
div[data-baseweb="select"] > div { border-radius: 16px; }

.card {
    background: #fff; border: 3px solid #2B2233; border-radius: 26px;
    box-shadow: 0 8px 0 #2B2233; padding: 1.2rem 1.5rem; margin: .8rem 0 1.4rem;
}
.card .row { display: flex; gap: .8rem; padding: .35rem 0; font-size: 1.1rem; }
.card .row .k { min-width: 2rem; text-align: center; }
.card .row .v b { color: #FF5C8A; }
</style>
""",
    unsafe_allow_html=True,
)

# ───────────────────────── State ─────────────────────────
ss = st.session_state
ss.setdefault("stage", 0)
ss.setdefault("seed", random.randint(1000, 9999))
ss.setdefault("celebrated", False)

# Keep widget values alive while the user navigates between steps
# (Streamlit drops the state of widgets that are not rendered on a run).
for _k in ("date_input", "time_choice", "custom_time", "activity_choice", "activity_custom",
           "cuisine_choice", "restaurant_name", "restaurant_addr", "reserved_cb",
           "partner_name", "partner_email"):
    if _k in ss:
        ss[_k] = ss[_k]

# Version-tolerant "full width" button argument
import inspect
STRETCH = ({"width": "stretch"} if "width" in inspect.signature(st.button).parameters
           else {"use_container_width": True})

TOTAL_STEPS = 5  # date, time, activity, restaurant, send


def go(n: int):
    ss.stage = n


def meme(text: str, width: int = 520):
    """Show a cat meme from cataas.com with the given caption."""
    tag = zlib.crc32(text.encode()) % 9999
    url = (
        f"https://cataas.com/cat/says/{quote(text)}"
        f"?fontSize=36&fontColor=white&width={width}&_={ss.seed}-{tag}"
    )
    st.markdown(f"![{text}]({url})")


def header(title: str, sub: str, step: int | None = None):
    if step:
        paws = "".join(
            f'<span class="{"on" if i < step else "off"}">🐾</span>' for i in range(TOTAL_STEPS)
        )
        st.markdown(f'<div class="paws">{paws}</div>', unsafe_allow_html=True)
    st.markdown(f'<h1 class="big">{title}</h1><div class="sub">{sub}</div>', unsafe_allow_html=True)


def nav(back_to: int | None, next_to: int | None, next_label="Next 🐾", disabled=False):
    c1, c2 = st.columns(2)
    if back_to is not None:
        c1.button("← Back", on_click=go, args=(back_to,), key=f"back{ss.stage}")
    if next_to is not None:
        c2.button(next_label, type="primary", on_click=go, args=(next_to,),
                  key=f"next{ss.stage}", disabled=disabled)


# ───────────────────────── ICS / links ─────────────────────────
def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line: str) -> str:
    """RFC 5545 line folding at 75 octets, without splitting UTF-8 characters."""
    out, cur, size = [], "", 0
    for ch in line:
        b = len(ch.encode("utf-8"))
        if size + b > 74:
            out.append(cur)
            cur, size = " ", 1
        cur += ch
        size += b
    out.append(cur)
    return "\r\n".join(out)


def build_ics(title, start_utc, end_utc, location, description, attendee_name="", attendee_email=""):
    fmt = "%Y%m%dT%H%M%SZ"
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Cat Date Planner//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "BEGIN:VEVENT",
        f"UID:{uuid.uuid4()}@cat-date-planner",
        f"DTSTAMP:{datetime.now(timezone.utc).strftime(fmt)}",
        f"DTSTART:{start_utc.strftime(fmt)}",
        f"DTEND:{end_utc.strftime(fmt)}",
        f"SUMMARY:{_esc(title)}",
        f"DESCRIPTION:{_esc(description)}",
    ]
    if location:
        lines.append(f"LOCATION:{_esc(location)}")
    if attendee_email:
        cn = _esc(attendee_name or attendee_email)
        lines.append(f"ATTENDEE;CN={cn};RSVP=TRUE:mailto:{attendee_email}")
    lines += [
        "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Date tomorrow! 🐱", "TRIGGER:-P1D", "END:VALARM",
        "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Date in 2 hours 🐾", "TRIGGER:-PT2H", "END:VALARM",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    return ("\r\n".join(_fold(l) for l in lines) + "\r\n").encode("utf-8")


def google_cal_url(title, start_utc, end_utc, location, description):
    fmt = "%Y%m%dT%H%M%SZ"
    return (
        "https://calendar.google.com/calendar/render?action=TEMPLATE"
        f"&text={quote(title)}&dates={start_utc.strftime(fmt)}/{end_utc.strftime(fmt)}"
        f"&details={quote(description)}&location={quote(location)}"
    )


# ───────────────────────── Options ─────────────────────────
TIME_PRESETS = {
    "🥐 Brunch · 11:00": time(11, 0),
    "☕ Afternoon · 15:00": time(15, 0),
    "🌇 Golden hour · 18:00": time(18, 0),
    "🌙 Dinner · 19:30": time(19, 30),
    "✨ Pick my own": None,
}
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
ZONES = ["Europe/Berlin", "Europe/London", "Europe/Paris", "Europe/Madrid", "America/New_York",
         "America/Chicago", "America/Los_Angeles", "Asia/Tokyo", "Asia/Singapore", "Australia/Sydney", "UTC"]

# ═════════════════════════ STAGE 0 — the ask ═════════════════════════
if ss.stage == 0:
    header("Will you go on a date with me? 🥺", "(there is only one right answer)")
    meme("will you go on a date with me?")

    c1, c2 = st.columns(2)
    c1.button("Yes! 💖", type="primary", key="yes_btn", on_click=go, args=(1,), **STRETCH)
    c2.button("No 🙀", key="no_btn", **STRETCH)

    g1, g2, g3 = st.columns(3)
    with g1:
        meme("i will share my tuna", 300)
    with g2:
        meme("pls say yes", 300)
    with g3:
        meme("i did my best", 300)

    # The runaway "No" button. This script reaches into the parent page (same origin),
    # finds the No button, and makes it flee from the mouse / finger. Clicks never get through.
    RUNAWAY_JS = """
<script>
const win = window.parent, doc = win.document;
const lines = ["No 🙀","Are you sure? 🥺","Too slow! 😹","Meow-ch…","Pretty please 🐟",
               "Can't catch me!","Nope 😼","Try again 🐾","Hehe 🐱","Still no?"];
let n = 0, last = 0;

function arm() {
  const btn = doc.querySelector('.st-key-no_btn button');
  if (!btn || btn.dataset.armed) return;
  btn.dataset.armed = '1';
  const label = btn.querySelector('p') || btn;

  function dodge(e) {
    if (e && e.cancelable) e.preventDefault();
    if (e && e.stopImmediatePropagation) e.stopImmediatePropagation();
    const now = Date.now();
    if (now - last < 180) return;      // don't spam while it is mid-jump
    last = now;
    n++;
    label.textContent = lines[n % lines.length];
    const r = btn.getBoundingClientRect();
    const w = r.width || 120, h = r.height || 44, pad = 14;
    const cx = (e && e.clientX) || 0, cy = (e && e.clientY) || 0;
    let x, y, tries = 0;
    do {
      x = pad + Math.random() * Math.max(1, win.innerWidth  - w - 2 * pad);
      y = pad + Math.random() * Math.max(1, win.innerHeight - h - 2 * pad);
      tries++;
    } while (tries < 25 && Math.hypot(x + w / 2 - cx, y + h / 2 - cy) < 180);
    Object.assign(btn.style, {
      position: 'fixed', zIndex: 99999, width: w + 'px',
      transition: 'left .22s ease-out, top .22s ease-out',
      left: x + 'px', top: y + 'px'
    });
    // the Yes button gets bigger and bigger
    const yes = doc.querySelector('.st-key-yes_btn button');
    if (yes) yes.style.transform = 'scale(' + Math.min(1 + n * 0.06, 1.7) + ')';
  }

  ['mouseenter', 'pointerdown', 'touchstart', 'focus'].forEach(t =>
    btn.addEventListener(t, dodge, { passive: false }));
  btn.addEventListener('click', dodge, true);

  // also flee when the cursor merely gets close
  doc.addEventListener('mousemove', e => {
    if (!btn.isConnected) return;
    const r = btn.getBoundingClientRect();
    const d = Math.hypot(e.clientX - (r.left + r.width / 2), e.clientY - (r.top + r.height / 2));
    if (d < 90) dodge(e);
  });
}
setInterval(arm, 250);
</script>
"""
    if hasattr(st, "iframe"):
        st.iframe(RUNAWAY_JS, height=1)
    else:
        components.html(RUNAWAY_JS, height=0)

# ═════════════════════════ STAGE 1 — date ═════════════════════════
elif ss.stage == 1:
    if not ss.celebrated:
        st.balloons()
        ss.celebrated = True
    header("Yay!! 🎉 Which day?", "pick a day, hooman", 1)
    meme("she said yes!!")

    today = date.today()
    default = ss.get("date") or today + timedelta(days=(5 - today.weekday()) % 7 or 7)
    ss.date = st.date_input("Date", value=default, min_value=today, key="date_input")
    st.caption(f"That's a {ss.date.strftime('%A')} 🐾")
    nav(0, 2)

# ═════════════════════════ STAGE 2 — time ═════════════════════════
elif ss.stage == 2:
    header("What time? ⏰", "i nap at 3, just saying", 2)
    meme("what time? i nap at 3")

    choice = st.radio("Vibe", list(TIME_PRESETS), key="time_choice")
    preset = TIME_PRESETS[choice]
    if preset is None:
        preset = st.time_input("Start time", value=time(19, 0), step=900, key="custom_time")
    ss.start_time = preset
    ss.hours = st.slider("How long? (hours)", 1.0, 8.0, ss.get("hours", 3.0), 0.5)
    with st.expander("Time zone"):
        ss.tz = st.selectbox("Time zone", ZONES, index=ZONES.index(ss.get("tz", "Europe/Berlin")))
    nav(1, 3)

# ═════════════════════════ STAGE 3 — activity ═════════════════════════
elif ss.stage == 3:
    header("What shall we do? 🎡", "zoomies are not an option", 3)
    meme("what shall we do?")

    if st.button("🎲 Surprise me"):
        st.session_state["activity_choice"] = random.choice(ACTIVITIES[:-1])
    pick = st.radio("Activity", ACTIVITIES, key="activity_choice")
    if pick.endswith("Something else…"):
        custom = st.text_input("Your idea", placeholder="Pottery class, arcade, sunrise hike…", key="activity_custom")
        ss.activity = custom.strip() or "Surprise activity"
    else:
        ss.activity = pick
    nav(2, 4)

# ═════════════════════════ STAGE 4 — restaurant ═════════════════════════
elif ss.stage == 4:
    header("Where do we eat? 🍽️", "snacks. very important.", 4)
    meme("snacks. important.")

    ss.cuisine = st.radio("Craving", CUISINES, key="cuisine_choice")
    ss.restaurant = st.text_input("Restaurant name", placeholder="Leave empty if we'll decide later",
                                  key="restaurant_name").strip()
    ss.address = st.text_input("Address (optional)", placeholder="Street, city — shows up on the map link",
                               key="restaurant_addr").strip()
    ss.reserved = st.checkbox("I'll reserve a table 📞", key="reserved_cb")
    nav(3, 5, "Almost done 🐾")

# ═════════════════════════ STAGE 5 — summary / send / save ═════════════════════════
else:
    header("It's a date! 💘", "she said yes. i'm so happy.", 5)
    meme("it's a date!")

    c1, c2 = st.columns(2)
    partner = c1.text_input("Their name", placeholder="Your favourite human", key="partner_name").strip()
    email = c2.text_input("Their email (optional)", placeholder="for the invite", key="partner_email").strip()

    tz = ZoneInfo(ss.get("tz", "Europe/Berlin"))
    start_local = datetime.combine(ss.date, ss.start_time, tzinfo=tz)
    end_local = start_local + timedelta(hours=ss.hours)
    start_utc, end_utc = start_local.astimezone(timezone.utc), end_local.astimezone(timezone.utc)

    place = ss.restaurant or f"{ss.cuisine} (place TBD)"
    location = ", ".join(x for x in [ss.restaurant, ss.address] if x)
    title = f"💘 Date with {partner}" if partner else "💘 Date night"
    description = (
        f"Activity: {ss.activity}\n"
        f"Food: {place}{' — table reserved' if ss.reserved else ''}\n"
        f"Planned by a very persuasive cat 🐱"
    )

    st.markdown(
        f"""
<div class="card">
  <div class="row"><span class="k">📅</span><span class="v"><b>{start_local.strftime('%A, %d %B %Y')}</b></span></div>
  <div class="row"><span class="k">⏰</span><span class="v">{start_local.strftime('%H:%M')} – {end_local.strftime('%H:%M')} ({tz.key})</span></div>
  <div class="row"><span class="k">🎡</span><span class="v">{ss.activity}</span></div>
  <div class="row"><span class="k">🍽️</span><span class="v">{place}{' · reserved' if ss.reserved else ''}</span></div>
  {f'<div class="row"><span class="k">📍</span><span class="v">{location}</span></div>' if location else ''}
</div>
""",
        unsafe_allow_html=True,
    )

    ics = build_ics(title, start_utc, end_utc, location, description, partner, email)
    st.download_button("📥 Save .ics (Google, Apple, Outlook…)", ics, file_name="date-night.ics",
                       mime="text/calendar", type="primary", **STRETCH)
    st.link_button("📅 Add to Google Calendar", google_cal_url(title, start_utc, end_utc, location, description),
                   **STRETCH)

    body = (
        f"Hi{' ' + partner if partner else ''}! 🐱\n\n"
        f"It's a date! Here's the plan:\n\n"
        f"📅 {start_local.strftime('%A, %d %B %Y')}, {start_local.strftime('%H:%M')} – {end_local.strftime('%H:%M')}\n"
        f"🎡 {ss.activity}\n🍽️ {place}\n{'📍 ' + location + chr(10) if location else ''}\n"
        f"(Tip: save the attached calendar file so you don't forget — meow!)"
    )
    mailto = f"mailto:{quote(email)}?subject={quote(title)}&body={quote(body)}"
    st.link_button("💌 Send the plan by email", mailto, **STRETCH)
    st.caption("Email apps can't attach files automatically — download the .ics above and attach it to the message.")

    g1, g2 = st.columns(2)
    with g1:
        meme("can't wait", 320)
    with g2:
        meme("purrfect", 320)

    b1, b2 = st.columns(2)
    b1.button("← Edit plan", on_click=go, args=(4,))
    if b2.button("🔄 Start over"):
        for k in list(ss.keys()):
            del ss[k]
        st.rerun()
