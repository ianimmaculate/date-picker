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
 border-radius: 999px; border: 2px solid #806B7E; background: #fff; color: #2B2233;
 font-weight: 600; padding: .55rem 1.5rem; box-shadow: 0 3px 0 #806B7E33;
 transition: transform .08s ease, box-shadow .08s ease; }
.stButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover {
 border-color: #806B7E; color: #2B2233; background: #FFE9A8; }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
 background: #FF5C8A; color: #fff; border-color: #806B7E; }
.stButton > button[kind="primary"]:hover { background: #ff7aa0; color: #fff; }
.cat-decline { display:inline-block; border-radius:999px; border:2px solid #806B7E;
 background:#fff; color:#2B2233; font-weight:600; padding:.55rem 1.5rem;
 box-shadow:0 3px 0 #806B7E33; text-decoration:none; }
.cat-decline:focus { outline:3px solid #FF5C8A; outline-offset:3px; }
.stTextInput input, .stDateInput input, .stTimeInput input, .stTextArea textarea,
div[data-baseweb="select"] > div { border-radius: 16px; }
div[data-baseweb="popover"] { z-index: 10000; }
div[data-baseweb="popover"] [role="option"] { white-space: normal; }
.card { background: #fff; border: 2px solid #806B7E; border-radius: 26px;
 box-shadow: 0 4px 0 #806B7E26; padding: 1.2rem 1.5rem; margin: .8rem 0 1.4rem; }
.card .row { display: flex; gap: .8rem; padding: .35rem 0; font-size: 1.1rem; }
.card .row .k { min-width: 2rem; text-align: center; }
.card .row .v b { color: #FF5C8A; overflow-wrap: anywhere; }
"""
