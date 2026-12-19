"""
🐾 Cat Date Planner — a Streamlit app that asks someone on a date
(and does not accept "no" for an answer).

Run:
    pip install "streamlit>=1.40"
    streamlit run app.py

Animated cartoon cat illustrations are drawn directly in the app.
"""

import random
from html import escape
import uuid
import zlib
from datetime import date, datetime, time, timedelta, timezone
from urllib.parse import quote
from zoneinfo import ZoneInfo

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Date? 🐾", page_icon="🐱", layout="wide")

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
.block-container {
    max-width: 1120px; padding: 1.6rem clamp(.8rem, 4vw, 2.5rem) 0;
}

h1.big {
    font-size: clamp(2rem, 4vw, 3rem); line-height: 1.1; text-align: center;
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
    max-width: 100%; height: auto;
}

.cartoon-cat-card {
    --cat-fur: #2B2233;
    --cat-light: #F7C8A8;
    --cat-accent: #FF5C8A;
    position: relative; width: min(100%, var(--cat-width)); margin: .5rem auto 1.1rem;
    overflow: hidden; border: 4px solid #fff; border-radius: 26px;
    background:
        radial-gradient(circle at 18% 22%, #FFFFFFB8 0 3px, transparent 4px),
        radial-gradient(circle at 84% 28%, #FFFFFFA8 0 4px, transparent 5px),
        linear-gradient(145deg, #CDB4FF 0%, #FFE9A8 52%, #B8F2E6 100%);
    box-shadow: 0 8px 0 #2B22331a;
}
.cartoon-cat-card.cat-lilac {
    --cat-fur: #8C68C9; --cat-light: #E8DCFF; --cat-accent: #FF5C8A;
}
.cartoon-cat-card.cat-ginger {
    --cat-fur: #D88143; --cat-light: #FFE1B8; --cat-accent: #B74368;
}
.cartoon-cat-card.cat-tuxedo {
    --cat-fur: #2B2233; --cat-light: #FFF8EE; --cat-accent: #FF5C8A;
}
.cartoon-cat-card.cat-mint {
    --cat-fur: #4C9A88; --cat-light: #D6FFF2; --cat-accent: #FF5C8A;
}
.cartoon-cat-art {
    display: block; width: 100%; height: auto; max-height: 310px;
}
.cartoon-cat-bubble {
    position: absolute; top: 10%; left: 5%; max-width: 46%; padding: .55rem .85rem;
    border: 2px solid #2B2233; border-radius: 18px 18px 18px 5px;
    background: #fff; color: #2B2233; font-weight: 600; line-height: 1.2;
    box-shadow: 0 3px 0 #2B223322;
}
.cartoon-cat-body { transform-box: fill-box; transform-origin: center bottom; animation: cat-bounce 2.3s ease-in-out infinite; }
.cartoon-cat-tail { transform-box: fill-box; transform-origin: 12% 80%; animation: cat-tail 1.1s ease-in-out infinite alternate; }
.cartoon-cat-blink { animation: cat-blink 4.2s infinite; }
.cartoon-cat-sparkle { transform-box: fill-box; transform-origin: center; animation: sparkle 2.4s ease-in-out infinite; }
@keyframes cat-bounce { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-7px); } }
@keyframes cat-tail { from { transform: rotate(-12deg); } to { transform: rotate(14deg); } }
@keyframes cat-blink { 0%, 45%, 49%, 100% { transform: scaleY(1); } 47% { transform: scaleY(.08); } }
@keyframes sparkle { 0%, 100% { opacity: .55; transform: scale(.8) rotate(-8deg); } 50% { opacity: 1; transform: scale(1.12) rotate(8deg); } }
@media (prefers-reduced-motion: reduce) {
    .cartoon-cat-body, .cartoon-cat-tail, .cartoon-cat-blink, .cartoon-cat-sparkle {
        animation: none;
    }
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
div[data-baseweb="popover"] { z-index: 10000; }
div[data-baseweb="popover"] [role="option"] { white-space: normal; }

.card {
    background: #fff; border: 3px solid #2B2233; border-radius: 26px;
    box-shadow: 0 8px 0 #2B2233; padding: 1.2rem 1.5rem; margin: .8rem 0 1.4rem;
}
.card .row { display: flex; gap: .8rem; padding: .35rem 0; font-size: 1.1rem; }
.card .row .k { min-width: 2rem; text-align: center; }
.card .row .v b { color: #FF5C8A; }

.pixel-cat-scene {
    height: 68px; max-width: 1120px; margin: .7rem auto 0;
    position: relative; overflow: hidden; pointer-events: none;
}
.pixel-cat {
    --cat-color: #2B2233;
    position: absolute; width: 6px; height: 6px; bottom: 12px;
    background: var(--cat-color); image-rendering: pixelated;
    box-shadow:
        6px 0 var(--cat-color), 30px 0 var(--cat-color),
        0 6px var(--cat-color), 6px 6px var(--cat-color), 12px 6px var(--cat-color),
        24px 6px var(--cat-color), 30px 6px var(--cat-color), 36px 6px var(--cat-color),
        0 12px var(--cat-color), 6px 12px var(--cat-color), 12px 12px var(--cat-color),
        18px 12px var(--cat-color), 24px 12px var(--cat-color), 30px 12px var(--cat-color),
        36px 12px var(--cat-color),
        0 18px var(--cat-color), 6px 18px var(--cat-color), 12px 18px var(--cat-color),
        18px 18px var(--cat-color), 24px 18px var(--cat-color), 30px 18px var(--cat-color),
        36px 18px var(--cat-color),
        6px 24px var(--cat-color), 12px 24px var(--cat-color), 18px 24px var(--cat-color),
        24px 24px var(--cat-color), 30px 24px var(--cat-color), 36px 24px var(--cat-color),
        42px 24px var(--cat-color), 48px 24px var(--cat-color),
        6px 30px var(--cat-color), 12px 30px var(--cat-color), 18px 30px var(--cat-color),
        24px 30px var(--cat-color), 30px 30px var(--cat-color), 36px 30px var(--cat-color),
        6px 36px var(--cat-color), 12px 36px var(--cat-color),
        24px 36px var(--cat-color), 30px 36px var(--cat-color);
}
.pixel-cat::after {
    content: ""; position: absolute; left: 12px; top: 13px;
    width: 3px; height: 3px; background: #FF5C8A;
    box-shadow: 12px 0 #FF5C8A;
}
.pixel-cat--lilac { --cat-color: #8C68C9; left: 12%; transform: scale(.8); }
.pixel-cat--mint { --cat-color: #4C9A88; right: 12%; transform: scale(.8); }
.pixel-cat--walker { left: -60px; animation: cat-walk 24s linear infinite; }
@keyframes cat-walk {
    0% { left: -60px; transform: scaleX(1); }
    49% { left: calc(100% + 60px); transform: scaleX(1); }
    50% { left: calc(100% + 60px); transform: scaleX(-1); }
    99% { left: -60px; transform: scaleX(-1); }
    100% { left: -60px; transform: scaleX(1); }
}
@media (prefers-reduced-motion: reduce) {
    .pixel-cat--walker { left: 50%; animation: none; }
}
@media (max-width: 700px) {
    .pixel-cat-scene { height: 54px; }
    .pixel-cat--lilac { left: 4%; }
    .pixel-cat--mint { right: 4%; }
}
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
           "time_zone_picker", "cuisine_choice", "restaurant_search_area",
           "restaurant_min_rating", "restaurant_price_levels", "restaurant_name",
           "restaurant_addr", "reserved_cb",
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


def cartoon_cat(text: str, width: int = 520):
    """Render an animated, locally drawn cartoon cat with a speech bubble."""
    palettes = ("cat-tuxedo", "cat-lilac", "cat-ginger", "cat-mint")
    palette = palettes[zlib.crc32(text.encode()) % len(palettes)]
    caption = escape(text)
    st.markdown(
        f"""
<div class="cartoon-cat-card {palette}" style="--cat-width: {width}px" role="img"
     aria-label="Animated cartoon cat saying: {caption}">
  <div class="cartoon-cat-bubble">{caption}</div>
  <svg class="cartoon-cat-art" viewBox="0 0 520 300" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <path d="M0 248 Q120 225 245 250 T520 242 V300 H0Z" fill="#ffffff70"/>
    <g class="cartoon-cat-sparkle" fill="#fff">
      <path d="M405 55l5 13 13 5-13 5-5 13-5-13-13-5 13-5z"/>
      <path d="M105 126l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/>
    </g>
    <g class="cartoon-cat-body">
      <path class="cartoon-cat-tail" d="M343 220 Q426 238 411 174 Q405 145 380 160"
            fill="none" stroke="var(--cat-fur)" stroke-width="23" stroke-linecap="round"/>
      <ellipse cx="263" cy="220" rx="91" ry="57" fill="var(--cat-fur)"/>
      <ellipse cx="269" cy="227" rx="47" ry="37" fill="var(--cat-light)"/>
      <path d="M195 256q-3 18 21 18h29q12 0 9-13l-6-20m43 15q-3 18 20 18h27q12 0 8-13l-9-24"
            fill="var(--cat-light)" stroke="var(--cat-fur)" stroke-width="7" stroke-linecap="round"/>
      <path d="M202 127 195 66l52 34q21-8 43-2l46-39-1 67q18 22 13 54-7 58-78 58t-84-58q-4-30 16-53Z"
            fill="var(--cat-fur)" stroke="#2B2233" stroke-width="7" stroke-linejoin="round"/>
      <path d="m210 91 29 18-31 13zm107 0-28 20 30 10z" fill="var(--cat-light)"/>
      <ellipse class="cartoon-cat-blink" cx="239" cy="150" rx="7" ry="11" fill="#2B2233"/>
      <ellipse class="cartoon-cat-blink" cx="301" cy="150" rx="7" ry="11" fill="#2B2233"/>
      <path d="m264 166 10 0-5 7z" fill="var(--cat-accent)"/>
      <path d="M269 173q-8 12-17 2m17-2q8 12 17 2" fill="none" stroke="#2B2233" stroke-width="4" stroke-linecap="round"/>
      <path d="m233 168-37-6m38 14-37 5m101-13 37-6m-38 14 37 5"
            fill="none" stroke="var(--cat-light)" stroke-width="3" stroke-linecap="round"/>
      <path d="M247 108q22 15 44 0" fill="none" stroke="var(--cat-light)" stroke-width="8" stroke-linecap="round"/>
    </g>
  </svg>
</div>
""",
        unsafe_allow_html=True,
    )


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


def google_maps_restaurant_url(
    cuisine: str, search_area: str, min_rating: str, price_levels: list[str]
) -> str:
    """Build a Google Maps search using the selected location and restaurant preferences."""
    cuisine_name = cuisine.split(" ", 1)[-1]
    query = [f"{cuisine_name} restaurants" if cuisine_name != "Cook at home" else "restaurants"]
    query.append(f"near {search_area}")
    if min_rating != "Any":
        query.append(f"rated {min_rating} stars or higher")
    if price_levels:
        query.append(f"price level {' or '.join(price_levels)}")
    return f"https://www.google.com/maps/search/?api=1&query={quote(' '.join(query))}"


def muse_planning_prompt(
    partner: str,
    start_local: datetime,
    hours: float,
    activity: str,
    cuisine: str,
    restaurant: str,
    address: str,
    reserved: bool,
    search_area: str,
    min_rating: str,
    price_levels: list[str],
) -> str:
    """Format the date details as a prompt the user can copy into Muse."""
    place = restaurant or "Not chosen yet"
    location = address or "Not specified"
    price_preference = ", ".join(price_levels) if price_levels else "No price preference"
    return (
        "Help me improve the plan for this date. Keep the people and preferences below in mind, "
        "suggest practical improvements, and don't claim live availability.\n\n"
        f"Guest: {partner or 'not specified'}\n"
        f"Date and local start time: {start_local.strftime('%A, %d %B %Y at %H:%M %Z')}\n"
        f"Duration: {hours:g} hours\n"
        f"Activity: {activity}\n"
        f"Food preference: {cuisine}\n"
        f"Restaurant: {place}\n"
        f"Restaurant address: {location}\n"
        f"Restaurant search area: {search_area or 'not specified'}\n"
        f"Minimum restaurant rating preference: {min_rating}\n"
        f"Restaurant price preference: {price_preference}\n"
        f"Reservation planned: {'yes' if reserved else 'no'}\n\n"
        "Please return one recommended itinerary with sensible timing and logistics, plus two "
        "alternatives. Call out any assumptions and include a simple backup if the restaurant "
        "or activity is unavailable."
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
    cartoon_cat("will you go on a date with me?")

    c1, c2 = st.columns(2)
    c1.button("Yes! 💖", type="primary", key="yes_btn", on_click=go, args=(1,), **STRETCH)
    c2.button("No 🙀", key="no_btn", **STRETCH)

    g1, g2, g3 = st.columns(3)
    with g1:
        cartoon_cat("i will share my tuna", 300)
    with g2:
        cartoon_cat("pls say yes", 300)
    with g3:
        cartoon_cat("i did my best", 300)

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
    cartoon_cat("she said yes!!")

    today = date.today()
    default = ss.get("date") or today + timedelta(days=(5 - today.weekday()) % 7 or 7)
    ss.date = st.date_input("Date", value=default, min_value=today, key="date_input")
    st.caption(f"That's a {ss.date.strftime('%A')} 🐾")
    nav(0, 2)

# ═════════════════════════ STAGE 2 — time ═════════════════════════
elif ss.stage == 2:
    header("What time? ⏰", "i nap at 3, just saying", 2)
    cartoon_cat("what time? i nap at 3")

    choice = st.radio("Vibe", list(TIME_PRESETS), key="time_choice")
    preset = TIME_PRESETS[choice]
    if preset is None:
        preset = st.time_input("Start time", value=time(19, 0), step=900, key="custom_time")
    ss.start_time = preset
    ss.hours = st.slider("How long? (hours)", 1.0, 8.0, ss.get("hours", 3.0), 0.5)
    ss.tz = st.selectbox(
        "Time zone",
        ZONES,
        index=ZONES.index(ss.get("tz", "Europe/Berlin")),
        key="time_zone_picker",
        help="The date and start time in the final plan use this time zone.",
    )
    nav(1, 3)

# ═════════════════════════ STAGE 3 — activity ═════════════════════════
elif ss.stage == 3:
    header("What shall we do? 🎡", "zoomies are not an option", 3)
    cartoon_cat("what shall we do?")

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
    cartoon_cat("snacks. important.")

    ss.cuisine = st.radio("Craving", CUISINES, key="cuisine_choice")
    ss.search_area = st.text_input(
        "Search restaurants near",
        placeholder="Address, neighborhood, or city",
        key="restaurant_search_area",
    ).strip()
    f1, f2 = st.columns(2)
    with f1:
        ss.min_rating = st.selectbox(
            "Minimum rating", ["Any", "3.5+", "4.0+", "4.5+"], key="restaurant_min_rating"
        )
    with f2:
        ss.price_levels = st.multiselect(
            "Price levels", ["$", "$$", "$$$", "$$$$"], key="restaurant_price_levels"
        )
    if ss.search_area:
        st.link_button(
            "🗺️ Find matching restaurants on Google Maps",
            google_maps_restaurant_url(
                ss.cuisine, ss.search_area, ss.min_rating, ss.price_levels
            ),
            **STRETCH,
        )
        st.caption(
            "Maps opens a search for this cuisine and location with your rating and price "
            "preferences in the query. Google may treat those preferences as suggestions, "
            "not strict filters."
        )
    else:
        st.caption("Add a search area to get a Google Maps restaurant search.")
    ss.restaurant = st.text_input("Restaurant name", placeholder="Leave empty if we'll decide later",
                                  key="restaurant_name").strip()
    ss.address = st.text_input("Address (optional)", placeholder="Street, city — shows up on the map link",
                               key="restaurant_addr").strip()
    ss.reserved = st.checkbox("I'll reserve a table 📞", key="reserved_cb")
    nav(3, 5, "Almost done 🐾")

# ═════════════════════════ STAGE 5 — summary / send / save ═════════════════════════
else:
    header("It's a date! 💘", "she said yes. i'm so happy.", 5)
    cartoon_cat("it's a date!")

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

    st.subheader("Want Muse to refine the plan?")
    st.caption("Copy this planning prompt and paste it into Muse.")
    st.code(
        muse_planning_prompt(
            partner,
            start_local,
            ss.hours,
            ss.activity,
            ss.cuisine,
            ss.restaurant,
            ss.address,
            ss.reserved,
            ss.get("search_area", ""),
            ss.get("min_rating", "Any"),
            ss.get("price_levels", []),
        ),
        language="text",
    )

    g1, g2 = st.columns(2)
    with g1:
        cartoon_cat("can't wait", 320)
    with g2:
        cartoon_cat("purrfect", 320)

    b1, b2 = st.columns(2)
    b1.button("← Edit plan", on_click=go, args=(4,))
    if b2.button("🔄 Start over"):
        for k in list(ss.keys()):
            del ss[k]
        st.rerun()

st.markdown(
    """
<div class="pixel-cat-scene" aria-hidden="true">
  <span class="pixel-cat pixel-cat--lilac"></span>
  <span class="pixel-cat pixel-cat--walker"></span>
  <span class="pixel-cat pixel-cat--mint"></span>
</div>
""",
    unsafe_allow_html=True,
)
