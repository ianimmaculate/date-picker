APP_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&family=Caveat:wght@600&display=swap');
html, body, .stApp, [class*="st-"], button, input, textarea { font-family: 'Fredoka', system-ui, sans-serif; }
.stApp { background: radial-gradient(circle at 12% 8%, #CDB4FF55 0, transparent 38%),
 radial-gradient(circle at 90% 85%, #B8F2E688 0, transparent 40%), #FFE3EC; color: #2B2233; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1120px; padding: 1.6rem clamp(.8rem, 4vw, 2.5rem) 0; }
h1.big { font-size: clamp(2rem, 4vw, 3rem); line-height: 1.1; text-align: center;
 color: #2B2233; margin: .2rem 0 .4rem; font-weight: 700; }
.sub { font-family: 'Caveat', cursive; font-size: 1.7rem; text-align: center;
 color: #FF5C8A; margin-bottom: 1rem; }
.paws { text-align: center; letter-spacing: .35rem; font-size: 1.3rem; margin-bottom: .6rem; }
.paws .off { opacity: .22; filter: grayscale(1); }
.stButton > button, .stDownloadButton > button, .stLinkButton > a {
 border-radius: 999px; border: 3px solid #2B2233; background: #fff; color: #2B2233;
 font-weight: 600; padding: .55rem 1.5rem; box-shadow: 0 5px 0 #2B2233;
 transition: transform .08s ease, box-shadow .08s ease; }
.stButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover {
 border-color: #2B2233; color: #2B2233; background: #FFE9A8; }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
 background: #FF5C8A; color: #fff; border-color: #2B2233; }
.stButton > button[kind="primary"]:hover { background: #ff7aa0; color: #fff; }
.cat-decline { display:inline-block; border-radius:999px; border:3px solid #2B2233;
 background:#fff; color:#2B2233; font-weight:600; padding:.55rem 1.5rem;
 box-shadow:0 5px 0 #2B2233; text-decoration:none; }
.cat-decline:focus { outline:3px solid #FF5C8A; outline-offset:3px; }
.stTextInput input, .stDateInput input, .stTimeInput input, .stTextArea textarea,
div[data-baseweb="select"] > div { border-radius: 16px; }
div[data-baseweb="popover"] { z-index: 10000; }
div[data-baseweb="popover"] [role="option"] { white-space: normal; }
.card { background: #fff; border: 3px solid #2B2233; border-radius: 26px;
 box-shadow: 0 8px 0 #2B2233; padding: 1.2rem 1.5rem; margin: .8rem 0 1.4rem; }
.card .row { display: flex; gap: .8rem; padding: .35rem 0; font-size: 1.1rem; }
.card .row .k { min-width: 2rem; text-align: center; }
.card .row .v b { color: #FF5C8A; overflow-wrap: anywhere; }
.cartoon-cat-card { --cat-fur: #2B2233; --cat-light: #F7C8A8; --cat-accent: #FF5C8A;
 position: relative; width: min(100%, var(--cat-width)); margin: .5rem auto 1.1rem;
 overflow: hidden; border: 4px solid #fff; border-radius: 26px;
 background: radial-gradient(circle at 18% 22%, #FFFFFFB8 0 3px, transparent 4px),
 radial-gradient(circle at 84% 28%, #FFFFFFA8 0 4px, transparent 5px),
 linear-gradient(145deg, #CDB4FF 0%, #FFE9A8 52%, #B8F2E6 100%);
 box-shadow: 0 8px 0 #2B22331a; }
.cartoon-cat-card.cat-lilac { --cat-fur: #8C68C9; --cat-light: #E8DCFF; }
.cartoon-cat-card.cat-ginger { --cat-fur: #D88143; --cat-light: #FFE1B8; --cat-accent: #B74368; }
.cartoon-cat-card.cat-tuxedo { --cat-fur: #2B2233; --cat-light: #FFF8EE; }
.cartoon-cat-card.cat-mint { --cat-fur: #4C9A88; --cat-light: #D6FFF2; }
.cartoon-cat-art { display: block; width: 100%; height: auto; max-height: 310px; }
.cartoon-cat-bubble { position: absolute; top: 10%; left: 5%; max-width: 46%; padding: .55rem .85rem;
 border: 2px solid #2B2233; border-radius: 18px 18px 18px 5px; background: #fff;
 color: #2B2233; font-weight: 600; line-height: 1.2; overflow-wrap: anywhere;
 box-shadow: 0 3px 0 #2B223322; }
.cartoon-cat-body { transform-box: fill-box; transform-origin: center bottom; animation: cat-bounce 2.3s ease-in-out infinite; }
.cartoon-cat-tail { transform-box: fill-box; transform-origin: 12% 80%; animation: cat-tail 1.1s ease-in-out infinite alternate; }
.cartoon-cat-blink { animation: cat-blink 4.2s infinite; }
.cartoon-cat-sparkle { transform-box: fill-box; transform-origin: center; animation: sparkle 2.4s ease-in-out infinite; }
@keyframes cat-bounce { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-7px); } }
@keyframes cat-tail { from { transform: rotate(-12deg); } to { transform: rotate(14deg); } }
@keyframes cat-blink { 0%, 45%, 49%, 100% { transform: scaleY(1); } 47% { transform: scaleY(.08); } }
@keyframes sparkle { 0%, 100% { opacity: .55; transform: scale(.8) rotate(-8deg); }
 50% { opacity: 1; transform: scale(1.12) rotate(8deg); } }
@media (prefers-reduced-motion: reduce) {
 .cartoon-cat-body, .cartoon-cat-tail, .cartoon-cat-blink, .cartoon-cat-sparkle { animation: none; }
}
.pixel-cat-scene { height: 68px; max-width: 1120px; margin: .7rem auto 0;
 position: relative; overflow: hidden; pointer-events: none; }
.pixel-cat { --cat-color: #2B2233; position: absolute; width: 6px; height: 6px; bottom: 12px;
 background: var(--cat-color); image-rendering: pixelated;
 box-shadow: 6px 0 var(--cat-color),30px 0 var(--cat-color),
 0 6px var(--cat-color),6px 6px var(--cat-color),12px 6px var(--cat-color),24px 6px var(--cat-color),30px 6px var(--cat-color),36px 6px var(--cat-color),
 0 12px var(--cat-color),6px 12px var(--cat-color),12px 12px var(--cat-color),18px 12px var(--cat-color),24px 12px var(--cat-color),30px 12px var(--cat-color),36px 12px var(--cat-color),
 0 18px var(--cat-color),6px 18px var(--cat-color),12px 18px var(--cat-color),18px 18px var(--cat-color),24px 18px var(--cat-color),30px 18px var(--cat-color),36px 18px var(--cat-color),
 6px 24px var(--cat-color),12px 24px var(--cat-color),18px 24px var(--cat-color),24px 24px var(--cat-color),30px 24px var(--cat-color),36px 24px var(--cat-color),42px 24px var(--cat-color),48px 24px var(--cat-color),
 6px 30px var(--cat-color),12px 30px var(--cat-color),18px 30px var(--cat-color),24px 30px var(--cat-color),30px 30px var(--cat-color),36px 30px var(--cat-color),
 6px 36px var(--cat-color),12px 36px var(--cat-color),24px 36px var(--cat-color),30px 36px var(--cat-color); }
.pixel-cat::after { content: ""; position: absolute; left: 12px; top: 13px; width: 3px; height: 3px;
 background: #FF5C8A; box-shadow: 12px 0 #FF5C8A; }
.pixel-cat--lilac { --cat-color: #8C68C9; left: 12%; transform: scale(.8); }
.pixel-cat--mint { --cat-color: #4C9A88; right: 12%; transform: scale(.8); }
.pixel-cat--walker { left: -60px; animation: cat-walk 24s linear infinite; }
@keyframes cat-walk { 0% { left: -60px; transform: scaleX(1); }
 49% { left: calc(100% + 60px); transform: scaleX(1); }
 50% { left: calc(100% + 60px); transform: scaleX(-1); }
 99% { left: -60px; transform: scaleX(-1); } 100% { left: -60px; transform: scaleX(1); } }
@media (prefers-reduced-motion: reduce) { .pixel-cat--walker { left: 50%; animation: none; } }
@media (max-width: 700px) { .pixel-cat-scene { height: 54px; }
 .pixel-cat--lilac { left: 4%; } .pixel-cat--mint { right: 4%; } }
@media (max-width: 600px) {
 .cartoon-cat-bubble { position: static; max-width: none; margin: .6rem .7rem 0; }
 .cartoon-cat-card { --cat-fur: #8C68C9; }
 .cartoon-cat-card.cat-tuxedo { --cat-fur: #8C68C9; --cat-light: #FFF8EE; }
}
"""
