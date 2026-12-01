import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import folium
from folium.plugins import HeatMap
from streamlit_folium import st_folium

from database.db import (
    init_db, get_all_locations, add_location, delete_location,
    log_prediction, get_prediction_history, log_report, get_user_reports
)
from ml.prediction import predict_coastal_risk, load_model
from ml.train_model import train_and_save_model
from utils.pdf_report import generate_risk_pdf

st.set_page_config(
    page_title="AI-Based Coastal Risk Mapping",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize SQLite DB & ML model
init_db()
load_model()

# Custom GIS Dark Navy & Cyan Styling
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(160deg, #06101f 0%, #0a1d37 55%, #071324 100%);
    }
    .hero-box {
        background: linear-gradient(135deg, rgba(14,116,144,0.35), rgba(15,33,58,0.85));
        border: 1px solid rgba(6,182,212,0.35);
        border-radius: 16px;
        padding: 28px;
        margin-bottom: 20px;
    }
    .metric-card {
        background: rgba(15, 33, 58, 0.78);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 12px;
        padding: 18px;
        text-align: center;
    }
    .metric-val {
        font-size: 2rem;
        font-weight: 700;
        color: #38bdf8;
    }
    .metric-lbl {
        font-size: 0.9rem;
        color: #cbd5e1;
    }
    .badge-high { background:#dc2626; color:white; padding:4px 12px; border-radius:20px; font-weight:600; }
    .badge-med  { background:#d97706; color:white; padding:4px 12px; border-radius:20px; font-weight:600; }
    .badge-low  { background:#16a34a; color:white; padding:4px 12px; border-radius:20px; font-weight:600; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# GLOBAL GLASSMORPHIC UI / UX THEME
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap');

/* App Background & Typography */
[data-testid="stAppViewContainer"] {
    background: radial-gradient(circle at 15% 15%, #0f2942 0%, #071120 45%, #040914 100%);
    color: #e2e8f0;
    font-family: 'Inter', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

/* Hide default multipage navigation (app / Admin Panel) */
[data-testid="stSidebarNav"] {
    display: none !important;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    letter-spacing: -0.02em;
}

/* Frosted Glass Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(10, 22, 40, 0.92) 0%, rgba(6, 14, 28, 0.96) 100%);
    border-right: 1px solid rgba(56, 189, 248, 0.18);
    backdrop-filter: blur(16px);
}

/* Sleek Full-Width Sidebar Navigation */
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    background: transparent !important;
    border: none !important;
    padding: 0 0 6px 4px !important;
    color: #64748b !important;
    font-size: 0.75rem !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.1em !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {
    display: flex;
    flex-direction: column;
    gap: 8px;
    width: 100%;
}

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label {
    width: 100% !important;
    background: rgba(15, 23, 42, 0.55) !important;
    border: 1px solid rgba(56, 189, 248, 0.14) !important;
    border-radius: 12px !important;
    padding: 11px 16px !important;
    margin: 0 !important;
    transition: all 0.2s ease !important;
    cursor: pointer !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label > div:first-child {
    display: none !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:hover {
    background: rgba(56, 189, 248, 0.14) !important;
    border-color: rgba(56, 189, 248, 0.45) !important;
    transform: translateX(3px);
}

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(135deg, rgba(2, 132, 199, 0.35), rgba(14, 165, 233, 0.2)) !important;
    border: 1px solid #38bdf8 !important;
    box-shadow: 0 4px 14px rgba(14, 165, 233, 0.25) !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) p {
    color: #ffffff !important;
    font-weight: 600 !important;
}

/* Hero Banner & Glass Cards */
.hero-box {
    background: linear-gradient(135deg, rgba(14, 36, 64, 0.78) 0%, rgba(9, 21, 38, 0.88) 100%);
    border: 1px solid rgba(56, 189, 248, 0.28);
    border-radius: 18px;
    padding: 26px 30px;
    margin-bottom: 22px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(14px);
}

.glass-card {
    background: rgba(13, 27, 48, 0.65);
    border: 1px solid rgba(56, 189, 248, 0.2);
    border-radius: 16px;
    padding: 20px 22px;
    margin-bottom: 16px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    backdrop-filter: blur(12px);
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.glass-card:hover {
    border-color: rgba(56, 189, 248, 0.48);
    transform: translateY(-2px);
}

/* KPI Metric Cards */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(15, 31, 56, 0.78), rgba(9, 19, 36, 0.88));
    border: 1px solid rgba(56, 189, 248, 0.24);
    border-left: 4px solid #38bdf8;
    border-radius: 14px;
    padding: 16px 18px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
}
[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
[data-testid="stMetricValue"] {
    color: #f8fafc !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 1.85rem !important;
}

/* Forms, Inputs & Tabs */
[data-testid="stForm"] {
    background: rgba(12, 25, 45, 0.72);
    border: 1px solid rgba(56, 189, 248, 0.22);
    border-radius: 16px;
    padding: 24px;
    backdrop-filter: blur(14px);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.3);
}

[data-baseweb="input"] > div {
    background-color: rgba(7, 15, 29, 0.85) !important;
    border: 1px solid rgba(56, 189, 248, 0.25) !important;
    border-radius: 10px !important;
    color: #f1f5f9 !important;
}
[data-baseweb="input"] > div:focus-within {
    border-color: #38bdf8 !important;
    box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.25) !important;
}

.stTabs [data-baseweb="tab-list"] {
    background: rgba(10, 20, 38, 0.75);
    border-radius: 12px;
    padding: 5px;
    gap: 6px;
    border: 1px solid rgba(56, 189, 248, 0.16);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    color: #94a3b8;
    font-weight: 600;
    padding: 8px 18px;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #0284c7, #0ea5e9) !important;
    color: #ffffff !important;
}

/* Primary & Submit Buttons */
.stButton > button, [data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(135deg, #0284c7 0%, #06b6d4 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.2rem !important;
    box-shadow: 0 4px 14px rgba(14, 165, 233, 0.35) !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(56, 189, 248, 0.55) !important;
}

/* Risk Status Pills */
.badge-high {
    background: rgba(239, 68, 68, 0.18);
    color: #fca5a5;
    border: 1px solid rgba(239, 68, 68, 0.5);
    padding: 4px 12px;
    border-radius: 999px;
    font-weight: 600;
    font-size: 0.85rem;
}
.badge-med {
    background: rgba(245, 158, 11, 0.18);
    color: #fcd34d;
    border: 1px solid rgba(245, 158, 11, 0.5);
    padding: 4px 12px;
    border-radius: 999px;
    font-weight: 600;
    font-size: 0.85rem;
}
.badge-low {
    background: rgba(16, 185, 129, 0.18);
    color: #6ee7b7;
    border: 1px solid rgba(16, 185, 129, 0.5);
    padding: 4px 12px;
    border-radius: 999px;
    font-weight: 600;
    font-size: 0.85rem;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# USER AUTHENTICATION (LOGIN / SIGN UP)
# ==========================================
import base64
import hashlib
import json
import sqlite3
import urllib.request
from database.db import DB_PATH

GITHUB_REPO = "supriya-cell06/ai_coastal_risk_streamlit"
DATA_BRANCH = "data"


def _hash_pw(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()


def _gh_request(endpoint: str, method: str = "GET", payload: dict = None):
    token = st.secrets.get("GITHUB_TOKEN", "")
    if not token:
        return None
    url = f"https://api.github.com/repos/{GITHUB_REPO}/{endpoint}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "streamlit-coastal-app",
    }
    data = json.dumps(payload).encode("utf-8") if payload else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def _load_users_from_github() -> dict:
    res = _gh_request(f"contents/users.json?ref={DATA_BRANCH}")
    if res and "content" in res:
        raw = base64.b64decode(res["content"]).decode("utf-8")
        return json.loads(raw)
    return {}


def _save_user_to_github(username: str, pw_hash: str):
    token = st.secrets.get("GITHUB_TOKEN", "")
    if not token:
        return
    branch_info = _gh_request(f"git/ref/heads/{DATA_BRANCH}")
    if not branch_info:
        main_info = _gh_request("git/ref/heads/main")
        if main_info and "object" in main_info:
            _gh_request("git/refs", method="POST", payload={
                "ref": f"refs/heads/{DATA_BRANCH}",
                "sha": main_info["object"]["sha"],
            })

    existing = _gh_request(f"contents/users.json?ref={DATA_BRANCH}")
    users_dict = {}
    file_sha = None
    if existing and "content" in existing:
        users_dict = json.loads(base64.b64decode(existing["content"]).decode("utf-8"))
        file_sha = existing.get("sha")

    users_dict[username] = pw_hash
    encoded = base64.b64encode(json.dumps(users_dict, indent=2).encode("utf-8")).decode("utf-8")
    payload = {
        "message": f"Register user {username}",
        "content": encoded,
        "branch": DATA_BRANCH,
    }
    if file_sha:
        payload["sha"] = file_sha
    _gh_request("contents/users.json", method="PUT", payload=payload)


def _init_users_table():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    conn.execute(
        "INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)",
        ("user", _hash_pw("user123")),
    )
    for uname, pwhash in _load_users_from_github().items():
        conn.execute(
            "INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)",
            (uname, pwhash),
        )
    conn.commit()
    conn.close()


def _verify_user(username: str, password: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT password_hash FROM users WHERE username = ?", (username.strip(),)
    ).fetchone()
    conn.close()
    return row is not None and row[0] == _hash_pw(password)


def _register_user(username: str, password: str) -> bool:
    clean_user = username.strip()
    pw_hash = _hash_pw(password)
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (clean_user, pw_hash),
        )
        conn.commit()
        conn.close()
        _save_user_to_github(clean_user, pw_hash)
        return True
    except sqlite3.IntegrityError:
        return False


_init_users_table()

if "logged_in_user" not in st.session_state:
    st.session_state["logged_in_user"] = None

if not st.session_state["logged_in_user"]:
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@700;800&family=Inter:wght@400;600;700&display=swap');

/* 1. Hide empty left sidebar & toolbar so login is dead-center */
[data-testid="stSidebar"], [data-testid="collapsedControl"], [data-testid="stToolbar"] {
    display: none !important;
}

/* 2. Fit full login screen cleanly without top or bottom clipping */
[data-testid="stMainBlockContainer"], .block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 1rem !important;
    max-width: 1150px !important;
    position: relative;
    z-index: 2;
}

/* 3. Deep Ocean Background behind Login */
[data-testid="stAppViewContainer"] {
    background: radial-gradient(circle at 50% 35%, #0a2a47 0%, #041222 55%, #020813 100%) !important;
}

/* 4. Full-Screen Realistic Ocean Wave Intro Overlay */
#real-wave-intro {
    position: fixed;
    inset: 0;
    z-index: 999999;
    background: radial-gradient(circle at 50% 30%, #071e36 0%, #020a14 75%);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    pointer-events: none;
    animation: oceanIntroFade 0.9s cubic-bezier(0.4, 0, 0.2, 1) 3.4s forwards;
}

.ocean-caustics {
    position: absolute;
    inset: -20%;
    background:
        radial-gradient(ellipse at 35% 45%, rgba(56, 189, 248, 0.22) 0%, transparent 55%),
        radial-gradient(ellipse at 68% 55%, rgba(6, 182, 212, 0.2) 0%, transparent 50%);
    filter: url(#real-water-filter);
    animation: causticShift 4s ease-in-out infinite alternate;
}

.real-wave-surge {
    position: absolute;
    left: -15%;
    right: -15%;
    bottom: -18%;
    height: 88vh;
    background: linear-gradient(
        180deg,
        rgba(240, 249, 255, 0.95) 0%,
        rgba(125, 211, 252, 0.85) 3.5%,
        rgba(14, 165, 233, 0.78) 11%,
        rgba(3, 105, 161, 0.88) 32%,
        rgba(7, 47, 84, 0.96) 68%,
        rgba(2, 12, 27, 1) 100%
    );
    border-radius: 46% 54% 0 0 / 16% 20% 0 0;
    box-shadow:
        0 -14px 45px rgba(56, 189, 248, 0.55),
        inset 0 18px 36px rgba(255, 255, 255, 0.45);
    filter: url(#real-water-filter);
    transform: translateY(100%) scaleX(1.05);
    animation: waveCrashIn 3.5s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}

.real-wave-swell {
    position: absolute;
    left: -20%;
    right: -20%;
    bottom: -22%;
    height: 76vh;
    background: linear-gradient(
        180deg,
        rgba(224, 242, 254, 0.75) 0%,
        rgba(34, 211, 238, 0.55) 5%,
        rgba(2, 132, 199, 0.72) 25%,
        rgba(4, 24, 48, 0.95) 85%
    );
    border-radius: 52% 48% 0 0 / 18% 14% 0 0;
    filter: url(#real-water-filter);
    transform: translateY(105%);
    animation: waveSwellIn 3.5s cubic-bezier(0.25, 1, 0.5, 1) 0.18s forwards;
}

.sea-spray-particles {
    position: absolute;
    inset: 0;
    background-image:
        radial-gradient(2.5px 2.5px at 22% 58%, rgba(255, 255, 255, 0.9) 50%, transparent 100%),
        radial-gradient(3px 3px at 38% 48%, rgba(186, 230, 253, 0.85) 50%, transparent 100%),
        radial-gradient(2px 2px at 52% 44%, rgba(255, 255, 255, 0.95) 50%, transparent 100%),
        radial-gradient(3.5px 3.5px at 66% 52%, rgba(125, 211, 252, 0.8) 50%, transparent 100%),
        radial-gradient(2px 2px at 78% 60%, rgba(255, 255, 255, 0.85) 50%, transparent 100%),
        radial-gradient(2.5px 2.5px at 45% 65%, rgba(224, 242, 254, 0.9) 50%, transparent 100%);
    opacity: 0;
    animation: sprayRise 2.4s ease-out 0.55s forwards;
}

.wave-words-stage {
    position: relative;
    z-index: 10;
    text-align: center;
    padding: 0 20px;
}

.pop-pill {
    display: inline-block;
    background: rgba(2, 16, 34, 0.65);
    border: 1px solid rgba(186, 230, 253, 0.55);
    color: #e0f2fe;
    font-family: 'Inter', sans-serif;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.16em;
    padding: 6px 16px;
    border-radius: 999px;
    margin-bottom: 16px;
    backdrop-filter: blur(8px);
    opacity: 0;
    transform: scale(0.3) translateY(30px);
    animation: wordPopSpring 0.65s cubic-bezier(0.34, 1.56, 0.64, 1) 0.7s forwards;
}

.pop-headline {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2.1rem, 4.5vw, 3.4rem);
    font-weight: 800;
    line-height: 1.15;
    margin: 0;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 14px;
}

.pop-word {
    display: inline-block;
    color: #ffffff;
    text-shadow:
        0 6px 24px rgba(2, 12, 27, 0.85),
        0 0 28px rgba(56, 189, 248, 0.75);
    opacity: 0;
    transform: scale(0.25) translateY(45px);
}

.pop-w1 { animation: wordPopSpring 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) 0.95s forwards; }
.pop-w2 {
    color: #7dd3fc;
    animation: wordPopSpring 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) 1.2s forwards;
}
.pop-w3 { animation: wordPopSpring 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) 1.45s forwards; }

.pop-sub {
    font-family: 'Inter', sans-serif;
    font-size: 1.02rem;
    font-weight: 500;
    color: #e0f2fe;
    margin-top: 14px;
    text-shadow: 0 2px 12px rgba(2, 12, 27, 0.9);
    opacity: 0;
    transform: scale(0.6) translateY(22px);
    animation: wordPopSpring 0.65s cubic-bezier(0.34, 1.56, 0.64, 1) 1.75s forwards;
}

@keyframes waveCrashIn {
    0% { transform: translateY(100%) rotate(-1.5deg) scaleX(1.06); }
    42% { transform: translateY(12%) rotate(1deg) scaleX(1.02); }
    68% { transform: translateY(20%) rotate(-0.8deg) scaleX(1.04); }
    100% { transform: translateY(96%) rotate(0deg) scaleX(1.05); }
}

@keyframes waveSwellIn {
    0% { transform: translateY(105%) rotate(1.5deg); }
    48% { transform: translateY(18%) rotate(-1deg); }
    100% { transform: translateY(100%) rotate(0deg); }
}

@keyframes sprayRise {
    0% { opacity: 0; transform: translateY(35px) scale(0.9); }
    40% { opacity: 1; transform: translateY(-12px) scale(1.03); }
    100% { opacity: 0; transform: translateY(-38px) scale(1.08); }
}

@keyframes wordPopSpring {
    0% { opacity: 0; transform: scale(0.25) translateY(42px); }
    70% { opacity: 1; transform: scale(1.08) translateY(-4px); }
    100% { opacity: 1; transform: scale(1) translateY(0); }
}

@keyframes causticShift {
    0% { transform: translate(-2%, -2%) scale(1); }
    100% { transform: translate(2%, 2%) scale(1.06); }
}

@keyframes oceanIntroFade {
    0% { opacity: 1; visibility: visible; }
    100% { opacity: 0; visibility: hidden; }
}

/* 5. Clean Login Tabs & Compact Form Styling */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(8, 18, 34, 0.88) !important;
    border: 1px solid rgba(56, 189, 248, 0.25) !important;
    border-radius: 12px !important;
    padding: 4px !important;
}
.stTabs [data-baseweb="tab"] {
    flex: 1 !important;
    justify-content: center !important;
    white-space: nowrap !important;
    border-radius: 8px !important;
    padding: 8px 18px !important;
}
[data-testid="stForm"] {
    padding: 18px 22px !important;
}
</style>

<svg width="0" height="0" style="position:absolute;">
    <defs>
        <filter id="real-water-filter" x="-15%" y="-15%" width="130%" height="130%">
            <feTurbulence type="fractalNoise" baseFrequency="0.016 0.042" numOctaves="4" seed="5" result="noise">
                <animate attributeName="baseFrequency" dur="6s" values="0.016 0.042;0.022 0.055;0.016 0.042" repeatCount="indefinite"/>
            </feTurbulence>
            <feDisplacementMap in="SourceGraphic" in2="noise" scale="32" xChannelSelector="R" yChannelSelector="G"/>
        </filter>
    </defs>
</svg>

<div id="real-wave-intro">
    <div class="ocean-caustics"></div>
    <div class="real-wave-surge"></div>
    <div class="real-wave-swell"></div>
    <div class="sea-spray-particles"></div>
    <div class="wave-words-stage">
        <div class="pop-pill">🌊 COASTAL VULNERABILITY INTELLIGENCE</div>
        <h1 class="pop-headline">
            <span class="pop-word pop-w1">AI-Based</span>
            <span class="pop-word pop-w2">Coastal Risk</span>
            <span class="pop-word pop-w3">Mapping</span>
        </h1>
        <div class="pop-sub">Satellite GIS &bull; Hydro-Meteorological Modeling &bull; Real-Time Risk Prediction</div>
    </div>
</div>
""", unsafe_allow_html=True)

    col_l, col_m, col_r = st.columns([0.8, 2.4, 0.8])
    with col_m:
        st.markdown("""
<div class="hero-box" style="text-align:center; padding: 20px 24px; margin-bottom: 14px;">
    <div style="display:inline-flex; align-items:center; gap:6px; background:rgba(56,189,248,0.1); border:1px solid rgba(56,189,248,0.35); color:#38bdf8; font-size:0.72rem; font-weight:700; letter-spacing:0.12em; padding:4px 14px; border-radius:999px; margin-bottom:10px; white-space:nowrap;">
        <span style="width:6px; height:6px; border-radius:50%; background:#38bdf8; display:inline-block;"></span>
        SATELLITE GIS &bull; ML VULNERABILITY ENGINE
    </div>
    <h1 style="color:#f8fafc; font-size:1.72rem; margin:0 0 6px 0; line-height:1.2; white-space:nowrap;">🌊 AI-Based Coastal Risk Mapping</h1>
    <p style="color:#94a3b8; font-size:0.88rem; margin:0; line-height:1.4;">
        Sign in to access Indian coastline vulnerability analytics, interactive GIS maps, and personalized AI risk reports.
    </p>
</div>
""", unsafe_allow_html=True)

        tab_login, tab_signup = st.tabs(["🔒 Login", "📝 Sign Up"])

        with tab_login:
            with st.form("user_login_form"):
                u_name = st.text_input("Username", placeholder="Enter your username")
                u_pass = st.text_input("Password", type="password", placeholder="Enter your password")
                login_btn = st.form_submit_button("Login", use_container_width=True)
            if login_btn:
                if _verify_user(u_name, u_pass):
                    st.session_state["logged_in_user"] = u_name.strip()
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
            st.caption("Demo account — Username: `user` | Password: `user123`")

        with tab_signup:
            with st.form("user_signup_form"):
                new_u = st.text_input("Choose a Username")
                new_p = st.text_input("Choose a Password", type="password")
                confirm_p = st.text_input("Confirm Password", type="password")
                signup_btn = st.form_submit_button("Create Account", use_container_width=True)
            if signup_btn:
                if not new_u.strip() or len(new_p) < 4:
                    st.error("Username is required and password must be at least 4 characters.")
                elif new_p != confirm_p:
                    st.error("Passwords do not match.")
                elif _register_user(new_u, new_p):
                    st.session_state["logged_in_user"] = new_u.strip()
                    st.rerun()
                else:
                    st.error("That username is already taken.")
    st.stop()

current_user = st.session_state["logged_in_user"]
init_db()
df_locs = get_all_locations()

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================
with st.sidebar:
    st.markdown("## 🌊 Coastal Risk AI")
    st.markdown(f"""
    <div style="background: rgba(15, 31, 56, 0.75); border: 1px solid rgba(56, 189, 248, 0.25); border-radius: 12px; padding: 12px 14px; margin-bottom: 12px; display: flex; align-items: center; gap: 10px;">
        <div style="width: 34px; height: 34px; border-radius: 50%; background: linear-gradient(135deg, #0284c7, #38bdf8); color: #fff; font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: 0.95rem;">
            {current_user[0].upper()}
        </div>
        <div>
            <div style="color: #f8fafc; font-weight: 600; font-size: 0.92rem; line-height: 1.2;">{current_user}</div>
            <div style="color: #34d399; font-size: 0.75rem; font-weight: 500;">&#9679; Active Session</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state["logged_in_user"] = None
        st.rerun()
    st.divider()
    page = st.radio(
        "Navigation",
        [
            "🏠 Home",
            "📊 Dashboard",
            "🗺️ Coastal Risk Map",
            "🤖 AI Risk Analysis",
            "📄 Reports",
        ],
    )

# ==========================================
# 1. HOME / LANDING PAGE
# ==========================================
if page == "🏠 Home":
    st.markdown("""
    <div class="hero-box">
        <h1 style="color:#38bdf8; margin-bottom:8px;">🌊 AI-Based Coastal Risk Mapping</h1>
        <p style="font-size:1.1rem; color:#e2e8f0;">
            Interactive GIS & Machine Learning Decision Support System for evaluating coastal vulnerability
            across Indian coastlines (Karnataka, Kerala, Tamil Nadu, Goa, Maharashtra, and Andhra Pradesh).
        </p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Coastal Locations", len(df_locs))
    c2.metric("High-Risk Zones", int((df_locs["risk_level"] == "High Risk").sum()))
    c3.metric("States Covered", df_locs["state"].nunique())
    c4.metric("ML Algorithm", "Random Forest")

    st.subheader("Core Capabilities")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("#### 🗺️ Interactive GIS Mapping")
        st.write("Explore color-coded coastal risk markers, toggle vulnerability heatmaps, and filter by Indian coastal states.")
    with col2:
        st.markdown("#### 🤖 Random Forest AI Engine")
        st.write("Predict Low, Medium, or High coastal risk from 7 environmental parameters with probability scores and explanations.")
    with col3:
        st.markdown("#### 📄 Instant PDF Reports")
        st.write("Generate downloadable PDF risk assessment reports complete with parameters, factors, and mitigation strategies.")

# ==========================================
# 2. DASHBOARD
# ==========================================
elif page == "📊 Dashboard":
    st.title("📊 Coastal Risk Analytics Dashboard")

    total = len(df_locs)
    high = int((df_locs["risk_level"] == "High Risk").sum())
    med = int((df_locs["risk_level"] == "Medium Risk").sum())
    low = int((df_locs["risk_level"] == "Low Risk").sum())
    high_pct = round((high / total) * 100, 1) if total else 0

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Analyzed", total)
    c2.metric("🔴 High Risk", high)
    c3.metric("🟠 Medium Risk", med)
    c4.metric("🟢 Low Risk", low)
    c5.metric("High-Risk %", f"{high_pct}%")

    st.divider()
    col_a, col_b = st.columns(2)

    with col_a:
        risk_counts = df_locs["risk_level"].value_counts().reset_index()
        risk_counts.columns = ["Risk Level", "Count"]
        fig_pie = px.pie(
            risk_counts, names="Risk Level", values="Count", hole=0.45,
            color="Risk Level",
            color_discrete_map={"High Risk": "#ef4444", "Medium Risk": "#f59e0b", "Low Risk": "#22c55e"},
            title="Coastal Risk Distribution",
        )
        fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0")
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_b:
        fig_flood = px.bar(
            df_locs.sort_values("historical_flood_frequency", ascending=False).head(10),
            x="name", y="historical_flood_frequency", color="risk_level",
            color_discrete_map={"High Risk": "#ef4444", "Medium Risk": "#f59e0b", "Low Risk": "#22c55e"},
            title="Top 10 Locations by Historical Flood Frequency (/decade)",
            labels={"name": "Location", "historical_flood_frequency": "Flood Events"},
        )
        fig_flood.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0")
        st.plotly_chart(fig_flood, use_container_width=True)

    col_c, col_d = st.columns(2)
    with col_c:
        state_erosion = df_locs.groupby("state", as_index=False)["coastal_erosion_rate"].mean()
        fig_ero = px.bar(
            state_erosion, x="state", y="coastal_erosion_rate",
            color="coastal_erosion_rate", color_continuous_scale="Tealgrn",
            title="Average Coastal Erosion Rate by State (m/year)",
        )
        fig_ero.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0")
        st.plotly_chart(fig_ero, use_container_width=True)

    with col_d:
        fig_scatter = px.scatter(
            df_locs, x="coastal_elevation", y="sea_level_rise",
            size="population_density", color="risk_level", hover_name="name",
            color_discrete_map={"High Risk": "#ef4444", "Medium Risk": "#f59e0b", "Low Risk": "#22c55e"},
            title="Elevation vs Sea-Level Rise (Bubble Size = Population Density)",
        )
        fig_scatter.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0")
        st.plotly_chart(fig_scatter, use_container_width=True)

    st.subheader("🕒 Recent AI Prediction Activity")
    hist = get_prediction_history(10, username=current_user)
    if hist.empty:
        st.info("No custom predictions logged yet. Run an analysis in the **AI Risk Analysis** page.")
    else:
        st.dataframe(hist[["created_at", "location_name", "state", "predicted_risk", "risk_probability"]], use_container_width=True)

# ==========================================
# 3. INTERACTIVE COASTAL RISK MAP
# ==========================================
elif page == "🗺️ Coastal Risk Map":
    st.title("🗺️ Interactive Indian Coastal Risk Map")

    f1, f2, f3 = st.columns([2, 2, 1])
    states = ["All States"] + sorted(df_locs["state"].unique().tolist())
    sel_state = f1.selectbox("Filter by Coastline / State", states)
    sel_risk = f2.multiselect("Risk Levels", ["High Risk", "Medium Risk", "Low Risk"], default=["High Risk", "Medium Risk", "Low Risk"])
    show_heat = f3.checkbox("Show Risk Heatmap", value=True)

    filtered = df_locs.copy()
    if sel_state != "All States":
        filtered = filtered[filtered["state"] == sel_state]
    filtered = filtered[filtered["risk_level"].isin(sel_risk)]

    center_lat = filtered["latitude"].mean() if not filtered.empty else 13.5
    center_lon = filtered["longitude"].mean() if not filtered.empty else 77.5
    zoom = 7 if sel_state != "All States" else 5

    m = folium.Map(location=[center_lat, center_lon], zoom_start=zoom, tiles="OpenStreetMap")

    color_map = {"High Risk": "red", "Medium Risk": "orange", "Low Risk": "green"}
    heat_data = []

    for _, row in filtered.iterrows():
        c = color_map.get(row["risk_level"], "blue")
        popup_html = f"""
        <b>{row['name']}</b> ({row['state']})<br>
        <b>Risk:</b> {row['risk_level']} ({row['risk_probability']}%)<br>
        Elevation: {row['coastal_elevation']} m<br>
        Erosion: {row['coastal_erosion_rate']} m/yr<br>
        Sea-Level Rise: {row['sea_level_rise']} mm/yr<br>
        Flood Freq: {row['historical_flood_frequency']} /decade
        """
        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=9,
            color=c,
            fill=True,
            fill_color=c,
            fill_opacity=0.8,
            popup=folium.Popup(popup_html, max_width=260),
            tooltip=f"{row['name']} — {row['risk_level']}",
        ).add_to(m)

        weight = 1.0 if row["risk_level"] == "High Risk" else (0.6 if row["risk_level"] == "Medium Risk" else 0.25)
        heat_data.append([row["latitude"], row["longitude"], weight])

    if show_heat and heat_data:
        HeatMap(heat_data, radius=28, blur=20).add_to(m)

    st_folium(m, width=None, height=540, use_container_width=True)

    st.subheader("Filtered Coastal Locations")
    st.dataframe(
        filtered[["name", "state", "risk_level", "risk_probability", "coastal_elevation", "coastal_erosion_rate", "sea_level_rise"]],
        use_container_width=True,
    )

# ==========================================
# 4. AI RISK ANALYSIS
# ==========================================
elif page == "🤖 AI Risk Analysis":
    st.title("🤖 AI-Based Coastal Risk Prediction")
    st.caption("Powered by Scikit-learn Random Forest Classification (Simulated Academic Model)")

    preset_names = ["Custom Location"] + df_locs["name"].tolist()
    chosen = st.selectbox("Load Sample Coastal Location (Optional)", preset_names)

    defaults = {
        "name": "Custom Coastal Zone",
        "state": "Karnataka",
        "lat": 12.9141,
        "lon": 74.8560,
        "elev": 4.5,
        "dist": 1.0,
        "rain": 3000.0,
        "slr": 3.8,
        "ero": 2.6,
        "pop": 4000.0,
        "flood": 7,
    }
    if chosen != "Custom Location":
        r = df_locs[df_locs["name"] == chosen].iloc[0]
        defaults = {
            "name": r["name"], "state": r["state"], "lat": float(r["latitude"]), "lon": float(r["longitude"]),
            "elev": float(r["coastal_elevation"]), "dist": float(r["distance_from_coastline"]),
            "rain": float(r["rainfall_intensity"]), "slr": float(r["sea_level_rise"]),
            "ero": float(r["coastal_erosion_rate"]), "pop": float(r["population_density"]),
            "flood": int(r["historical_flood_frequency"]),
        }

    with st.form("prediction_form"):
        col1, col2 = st.columns(2)
        loc_name = col1.text_input("Location Name", value=defaults["name"])
        state = col2.selectbox(
            "Coastal State",
            ["Karnataka", "Kerala", "Tamil Nadu", "Goa", "Maharashtra", "Andhra Pradesh"],
            index=["Karnataka", "Kerala", "Tamil Nadu", "Goa", "Maharashtra", "Andhra Pradesh"].index(defaults["state"])
            if defaults["state"] in ["Karnataka", "Kerala", "Tamil Nadu", "Goa", "Maharashtra", "Andhra Pradesh"] else 0,
        )

        c1, c2, c3 = st.columns(3)
        elev = c1.number_input("Coastal Elevation (m)", 0.1, 50.0, defaults["elev"], 0.1)
        dist = c2.number_input("Distance from Coastline (km)", 0.05, 30.0, defaults["dist"], 0.1)
        rain = c3.number_input("Rainfall Intensity (mm/yr)", 200.0, 6000.0, defaults["rain"], 50.0)

        c4, c5, c6, c7 = st.columns(4)
        slr = c4.number_input("Sea-Level Rise (mm/yr)", 0.5, 10.0, defaults["slr"], 0.1)
        ero = c5.number_input("Coastal Erosion Rate (m/yr)", 0.1, 10.0, defaults["ero"], 0.1)
        pop = c6.number_input("Population Density (/km²)", 50.0, 25000.0, defaults["pop"], 100.0)
        flood = c7.number_input("Historical Floods (/decade)", 0, 25, defaults["flood"], 1)

        submitted = st.form_submit_button("🔍 Run AI Risk Prediction", use_container_width=True)

    if submitted:
        params = {
            "coastal_elevation": elev,
            "distance_from_coastline": dist,
            "rainfall_intensity": rain,
            "sea_level_rise": slr,
            "coastal_erosion_rate": ero,
            "population_density": pop,
            "historical_flood_frequency": flood,
        }
        res = predict_coastal_risk(params)
        log_prediction(loc_name, state, params, res["risk_level"], res["risk_probability"], username=current_user)
        color_map = {
            "High Risk": ("#ef4444", "rgba(239, 68, 68, 0.16)", "🚨"),
            "Medium Risk": ("#f59e0b", "rgba(245, 158, 11, 0.16)", "⚠️"),
            "Low Risk": ("#10b981", "rgba(16, 185, 129, 0.16)", "✅"),
        }
        border_col, bg_col, icon = color_map.get(res["risk_level"], ("#38bdf8", "rgba(56, 189, 248, 0.16)", "🌊"))

        st.markdown(f"""
        <div style="background:{bg_col}; border:1px solid {border_col}; border-left:6px solid {border_col}; border-radius:14px; padding:20px 24px; margin:14px 0;">
            <div style="font-size:0.8rem; text-transform:uppercase; letter-spacing:0.08em; color:#cbd5e1; font-weight:600;">AI Vulnerability Assessment</div>
            <div style="font-size:1.75rem; font-weight:700; color:#ffffff; margin:4px 0;">{icon} {res["risk_level"]} &mdash; {res["risk_probability"]:.1f}% Probability</div>
            <div style="font-size:0.9rem; color:#e2e8f0;">Evaluated across 7 hydro-meteorological and coastal geomorphology parameters.</div>
        </div>
        """, unsafe_allow_html=True)

        # Save in session state for PDF report download
        st.session_state["last_prediction"] = {
            "location_name": loc_name,
            "state": state,
            "coords": (defaults["lat"], defaults["lon"]),
            "params": params,
            "result": res,
        }

        badge_cls = "badge-high" if res["risk_level"] == "High Risk" else ("badge-med" if res["risk_level"] == "Medium Risk" else "badge-low")
        st.markdown(f'<h3>Predicted Result: <span class="{badge_cls}">{res["risk_level"]}</span> ({res["risk_probability"]}% confidence)</h3>', unsafe_allow_html=True)
        st.info(res["explanation"])

        col_l, col_r = st.columns(2)
        with col_l:
            st.subheader("Key Contributing Factors")
            for f in res["contributing_factors"]:
                st.write(f"• {f}")
            st.subheader("Risk Reduction Recommendations")
            for rec in res["recommendations"]:
                st.write(f"✅ {rec}")

        with col_r:
            fi_df = pd.DataFrame(res["feature_importance"])
            fig_fi = px.bar(
                fi_df, x="importance", y="feature", orientation="h",
                title="Random Forest Feature Importance (%)",
                color="importance", color_continuous_scale="Teal",
            )
            fig_fi.update_layout(yaxis=dict(autorange="reversed"), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0")
            st.plotly_chart(fig_fi, use_container_width=True)

        pdf_bytes = generate_risk_pdf(loc_name, state, (defaults["lat"], defaults["lon"]), params, res)
        st.download_button(
            "📥 Download PDF Risk Report",
            data=pdf_bytes,
            file_name=f"Coastal_Risk_Report_{loc_name.replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

# ==========================================
# 5. REPORTS PAGE
# ==========================================
elif page == "📄 Reports":
    st.title("📄 Coastal Risk Report Generator")
    st.write("Select any coastal location from the database to generate and download a formatted PDF Risk Assessment Report.")

    sel_loc_name = st.selectbox("Select Coastal Location", df_locs["name"].tolist())
    r = df_locs[df_locs["name"] == sel_loc_name].iloc[0]

    params = {
        "coastal_elevation": float(r["coastal_elevation"]),
        "distance_from_coastline": float(r["distance_from_coastline"]),
        "rainfall_intensity": float(r["rainfall_intensity"]),
        "sea_level_rise": float(r["sea_level_rise"]),
        "coastal_erosion_rate": float(r["coastal_erosion_rate"]),
        "population_density": float(r["population_density"]),
        "historical_flood_frequency": int(r["historical_flood_frequency"]),
    }
    res = predict_coastal_risk(params)

    c1, c2, c3 = st.columns(3)
    c1.metric("Location", f"{r['name']} ({r['state']})")
    c2.metric("AI Prediction", res["risk_level"])
    c3.metric("Risk Probability", f"{res['risk_probability']}%")

    pdf_bytes = generate_risk_pdf(r["name"], r["state"], (float(r["latitude"]), float(r["longitude"])), params, res)
    st.download_button(
        "📥 Download Complete PDF Report",
        data=pdf_bytes,
        file_name=f"Coastal_Risk_Report_{r['name'].replace(' ', '_')}.pdf",
        mime="application/pdf",
        use_container_width=True,
        on_click=log_report,
        args=(current_user, r["name"], r["state"], res["risk_level"], res["risk_probability"]),
    )

    st.divider()
    st.subheader(f"📁 {current_user}'s Downloaded Reports")
    my_reports = get_user_reports(current_user)
    if my_reports.empty:
        st.info("You haven't downloaded any reports yet.")
    else:
        st.dataframe(my_reports, use_container_width=True)

# ==========================================
# 6. ADMIN PANEL
# ==========================================
elif page == "⚙️ Admin Panel":
    st.title("⚙️ Admin Panel — Data & Model Management")

    tab1, tab2, tab3 = st.tabs(["➕ Add Location", "🗂️ Manage Records", "📜 Prediction History & ML"])

    with tab1:
        with st.form("add_loc_form"):
            c1, c2 = st.columns(2)
            name = c1.text_input("Location Name")
            state = c2.selectbox("State", ["Karnataka", "Kerala", "Tamil Nadu", "Goa", "Maharashtra", "Andhra Pradesh"])
            c3, c4 = st.columns(2)
            lat = c3.number_input("Latitude", 6.0, 24.0, 12.91, 0.01)
            lon = c4.number_input("Longitude", 68.0, 88.0, 74.85, 0.01)

            c5, c6, c7 = st.columns(3)
            elev = c5.number_input("Elevation (m)", 0.1, 50.0, 5.0)
            dist = c6.number_input("Distance from Coast (km)", 0.1, 30.0, 1.2)
            rain = c7.number_input("Rainfall (mm/yr)", 200.0, 6000.0, 2800.0)

            c8, c9, c10, c11 = st.columns(4)
            slr = c8.number_input("Sea-Level Rise (mm/yr)", 0.5, 10.0, 3.5)
            ero = c9.number_input("Erosion Rate (m/yr)", 0.1, 10.0, 2.2)
            pop = c10.number_input("Population Density", 50.0, 25000.0, 3200.0)
            flood = c11.number_input("Flood Freq (/decade)", 0, 25, 6)

            if st.form_submit_button("Save & Classify Location"):
                if not name.strip():
                    st.error("Please enter a location name.")
                else:
                    params = {
                        "coastal_elevation": elev, "distance_from_coastline": dist,
                        "rainfall_intensity": rain, "sea_level_rise": slr,
                        "coastal_erosion_rate": ero, "population_density": pop,
                        "historical_flood_frequency": flood,
                    }
                    pred = predict_coastal_risk(params)
                    add_location({
                        "name": name.strip(), "state": state, "latitude": lat, "longitude": lon,
                        **params, "risk_level": pred["risk_level"], "risk_probability": pred["risk_probability"],
                    })
                    st.success(f"Added {name} ({pred['risk_level']}, {pred['risk_probability']}%)!")
                    st.rerun()

    with tab2:
        st.dataframe(df_locs, use_container_width=True)
        del_id = st.number_input("Enter Location ID to Delete", min_value=1, step=1)
        if st.button("🗑️ Delete Location Record"):
            delete_location(int(del_id))
            st.warning(f"Deleted location ID {del_id}.")
            st.rerun()

    with tab3:
        if st.button("🔄 Retrain Random Forest Model"):
            payload = train_and_save_model(force_regenerate=True)
            load_model(force_reload=True)
            st.success(f"Model retrained successfully! New Test Accuracy: {payload['accuracy']}%")
        st.subheader("Prediction History Log")
        st.dataframe(get_prediction_history(50), use_container_width=True)
