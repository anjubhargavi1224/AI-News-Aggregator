import base64
import hashlib
import html
import io
import os
import random
import re
import tempfile
import time
import wave
from pathlib import Path

import streamlit as st
from openai import OpenAI
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# =========================================================
# PAGE CONFIG
# =========================================================
# Keep this as the first Streamlit page command.
st.set_page_config(
    page_title="Orbia AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# =========================================================
# STREAMLIT CLOUD SECRETS
# =========================================================
def load_cloud_secrets():
    """
    Make Streamlit Cloud secrets available as normal environment variables
    before importing pipeline/agents.

    This is important because agents.py creates ChatOpenAI objects during
    module import, and LangChain expects OPENAI_API_KEY to already exist.
    """
    for key in ("OPENAI_API_KEY", "TAVILY_API_KEY"):
        if os.getenv(key):
            continue

        try:
            value = st.secrets[key]
        except Exception:
            value = None

        if value:
            os.environ[key] = str(value)


load_cloud_secrets()


# IMPORTANT:
# pipeline imports agents.py, and agents.py initializes ChatOpenAI.
# Therefore this import must happen only after the secrets above are loaded.
from pipeline import run_research_pipeline


# =========================================================
# THEME
# =========================================================
st.html(
    """
    <style>
        :root {
            --black: #050505;
            --black-2: #0A0A0A;
            --card: #101010;
            --lime: #C7FF2E;
            --lime-soft: #D8FF68;
            --lavender: #B99AF4;
            --pink: #F5A9C8;
            --white: #F7F7F2;
            --muted: #918F91;
            --border: rgba(255,255,255,.10);
            --app-font:
                Inter,
                ui-sans-serif,
                system-ui,
                -apple-system,
                BlinkMacSystemFont,
                "Segoe UI",
                sans-serif;
        }

        * { box-sizing: border-box; }

        html, body, [class*="css"],
        .stApp,
        .stApp button,
        .stApp input,
        .stApp textarea,
        .stApp select,
        .stApp label {
            font-family: var(--app-font) !important;
        }

        .stApp {
            background:
                radial-gradient(circle at 8% 4%, rgba(199,255,46,.09), transparent 22rem),
                radial-gradient(circle at 92% 8%, rgba(185,154,244,.08), transparent 26rem),
                radial-gradient(circle at 52% 100%, rgba(245,169,200,.06), transparent 28rem),
                var(--black);
            color: var(--white);
        }

        .block-container {
            max-width: 1240px;
            padding-top: 1.1rem;
            padding-bottom: 4rem;
        }

        [data-testid="stHeader"] { background: transparent; }

        [data-testid="stDecoration"],
        footer,
        #MainMenu {
            display: none !important;
        }

        hr { border-color: var(--border) !important; }

        /* -------------------------------------------------
           TOP NAV
        ------------------------------------------------- */
        .nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: .55rem .2rem 1.15rem;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: .75rem;
        }

        .brand-mark {
            width: 43px;
            height: 43px;
            display: grid;
            place-items: center;
            border-radius: 50%;
            background: var(--lime);
            color: #090909;
            font-weight: 950;
            font-size: 1rem;
            box-shadow: 0 0 32px rgba(199,255,46,.22);
        }

        .brand-name {
            color: var(--white);
            font-weight: 850;
            letter-spacing: -.03em;
            font-size: 1rem;
        }

        .brand-meta {
            color: #787678;
            font-size: .7rem;
            margin-top: .1rem;
        }

        .online-pill {
            display: flex;
            align-items: center;
            gap: .48rem;
            border: 1px solid var(--border);
            background: rgba(12,12,12,.86);
            border-radius: 999px;
            padding: .5rem .75rem;
            color: #AAA7A9;
            font-size: .72rem;
        }

        .online-dot {
            width: 7px;
            height: 7px;
            background: var(--lime);
            border-radius: 50%;
            box-shadow: 0 0 10px rgba(199,255,46,.7);
        }

        /* -------------------------------------------------
           AI BUDDY PANEL
        ------------------------------------------------- */
        .st-key-buddy_panel {
            min-height: 585px;
            border-radius: 34px;
            padding: 1.65rem 1.65rem 1.4rem;
            border: 1px solid rgba(255,255,255,.08);
            background:
                radial-gradient(circle at 53% 44%, rgba(185,154,244,.08), transparent 13rem),
                linear-gradient(180deg, #050505, #080808);
            position: relative;
            overflow: hidden;
            box-shadow: 0 28px 80px rgba(0,0,0,.34);
        }

        .st-key-buddy_panel::before {
            content: "";
            position: absolute;
            width: 430px;
            height: 230px;
            right: -140px;
            top: -78px;
            opacity: .2;
            border-radius: 50%;
            border: 1px solid #7A787B;
            box-shadow:
                0 12px 0 -11px #7A787B,
                0 25px 0 -24px #7A787B,
                0 38px 0 -37px #7A787B,
                0 51px 0 -50px #7A787B,
                0 64px 0 -63px #7A787B,
                0 77px 0 -76px #7A787B,
                0 90px 0 -89px #7A787B;
            transform: rotate(-12deg);
        }

        .buddy-top {
            display: flex;
            flex-direction: column;
            align-items: center;
            position: relative;
            z-index: 2;
        }

        .buddy-label {
            padding: .42rem .8rem;
            color: #090909;
            background: var(--lime);
            border-radius: 999px;
            font-size: .72rem;
            font-weight: 900;
        }

        .status-line {
            display: flex;
            gap: .45rem;
            align-items: center;
            margin-top: .75rem;
            color: #777477;
            font-size: .68rem;
        }

        .status-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: var(--lime);
            box-shadow: 0 0 12px rgba(199,255,46,.62);
        }

        .orb-wrap {
            min-height: 300px;
            display: grid;
            place-items: center;
            position: relative;
        }

        .orb-ring {
            position: absolute;
            width: 252px;
            height: 252px;
            border-radius: 50%;
            border: 1px solid rgba(199,255,46,.07);
            animation: ringPulse 4s ease-in-out infinite;
        }

        .orb-ring::before,
        .orb-ring::after {
            content: "";
            position: absolute;
            border-radius: 50%;
            inset: 28px;
            border: 1px solid rgba(185,154,244,.07);
        }

        .orb-ring::after {
            inset: 54px;
            border-color: rgba(245,169,200,.07);
        }

        .orb {
            width: 196px;
            height: 196px;
            border-radius: 45% 55% 58% 42% / 54% 43% 57% 46%;
            position: relative;
            background:
                radial-gradient(circle at 30% 23%, rgba(255,255,255,.88) 0%, rgba(255,255,255,.2) 7%, transparent 17%),
                radial-gradient(circle at 73% 30%, #B99AF4 0%, rgba(185,154,244,.5) 13%, transparent 31%),
                radial-gradient(circle at 27% 72%, #C7FF2E 0%, rgba(199,255,46,.20) 13%, transparent 31%),
                radial-gradient(circle at 74% 75%, #F5A9C8 0%, rgba(245,169,200,.28) 15%, transparent 34%),
                radial-gradient(circle at 52% 50%, #1F1F23 0%, #080808 63%);
            box-shadow:
                inset 14px 14px 30px rgba(255,255,255,.09),
                inset -18px -20px 35px rgba(0,0,0,.7),
                0 0 35px rgba(185,154,244,.22),
                0 0 65px rgba(199,255,46,.08);
            animation: orbMorph 9s ease-in-out infinite, orbFloat 4.5s ease-in-out infinite;
        }

        .orb::after {
            content: "";
            position: absolute;
            inset: 10px;
            border-radius: inherit;
            border: 1px solid rgba(255,255,255,.09);
        }

        @keyframes orbMorph {
            0%,100% {
                border-radius: 45% 55% 58% 42% / 54% 43% 57% 46%;
            }
            35% {
                border-radius: 60% 40% 47% 53% / 43% 61% 39% 57%;
            }
            68% {
                border-radius: 38% 62% 55% 45% / 60% 42% 58% 40%;
            }
        }

        @keyframes orbFloat {
            0%,100% { transform: translateY(0) rotate(0deg); }
            50% { transform: translateY(-8px) rotate(3deg); }
        }

        @keyframes ringPulse {
            0%,100% { transform: scale(.96); opacity: .55; }
            50% { transform: scale(1.04); opacity: 1; }
        }

        .buddy-copy {
            text-align: center;
            max-width: 390px;
            margin: .1rem auto 0;
            color: #EEECEA;
            font-size: 1.12rem;
            line-height: 1.55;
            letter-spacing: -.025em;
        }

        .buddy-copy span { color: #777477; }

        .buddy-one-liner {
            max-width: 400px;
            text-align: center;
            margin: .75rem auto 0;
            color: #777477;
            font-size: .76rem;
            line-height: 1.55;
        }

        .voice-result {
            margin-top: .7rem;
            padding: .72rem .85rem;
            border-radius: 14px;
            background: #101010;
            border: 1px solid rgba(199,255,46,.16);
            color: #BFBCC0;
            font-size: .72rem;
            line-height: 1.5;
        }

        /* -------------------------------------------------
           RIGHT SIDE
        ------------------------------------------------- */
        .console-head {
            border-radius: 34px 34px 0 0;
            padding: 1.55rem 1.55rem .4rem;
        }

        .console-kicker {
            color: #7E7B7D;
            font-size: .72rem;
        }

        .console-title {
            max-width: 560px;
            color: #F5F3F1;
            font-size: clamp(2rem, 4vw, 3.35rem);
            font-weight: 450;
            letter-spacing: -.055em;
            line-height: 1.02;
            margin: .65rem 0 .7rem;
        }

        .console-title strong {
            color: var(--lime);
            font-weight: 780;
        }

        .console-sub {
            color: #767376;
            max-width: 500px;
            font-size: .8rem;
            line-height: 1.6;
        }

        .st-key-research_input_box {
            background: #070707;
            border: 1px solid var(--border);
            border-radius: 24px;
            padding: 1.05rem 1.05rem .75rem;
            box-shadow: 0 18px 55px rgba(0,0,0,.25);
        }

        div[data-testid="stTextInput"] label {
            color: #DAD8D8 !important;
            font-size: .76rem !important;
            font-weight: 700 !important;
        }

        div[data-testid="stTextInput"] input {
            min-height: 55px;
            color: var(--white);
            background: #111;
            border: 1px solid #292929;
            border-radius: 16px;
        }

        div[data-testid="stTextInput"] input:focus {
            border-color: var(--lime);
            box-shadow: 0 0 0 1px var(--lime);
        }

        div[data-testid="stTextInput"] input::placeholder {
            color: #656266;
        }

        .st-key-research_submit .stButton > button {
            min-height: 51px;
            border-radius: 16px;
            color: #0A0A0A !important;
            font-weight: 900;
            background: var(--lime);
            border: none;
        }

        .st-key-research_submit .stButton > button:hover {
            color: #0A0A0A !important;
            background: var(--lime-soft);
            transform: translateY(-1px);
        }

        .stButton > button {
            width: 100%;
            border-radius: 17px;
            min-height: 46px;
            font-weight: 750;
            color: #F0EEEE;
            background: #121212;
            border: 1px solid #282828;
            transition: .18s ease;
        }

        .stButton > button:hover {
            transform: translateY(-2px);
            color: #FFFFFF;
            background: #171717;
            border-color: #555;
        }

        .st-key-lime_quick button {
            background: var(--lime) !important;
            color: #0A0A0A !important;
            border-color: transparent !important;
            min-height: 95px !important;
        }

        .st-key-lavender_quick button {
            background: var(--lavender) !important;
            color: #0A0A0A !important;
            border-color: transparent !important;
            min-height: 95px !important;
        }

        .st-key-pink_quick button {
            background: var(--pink) !important;
            color: #0A0A0A !important;
            border-color: transparent !important;
            min-height: 95px !important;
        }

        .mini-heading-row {
            display: flex;
            align-items: end;
            justify-content: space-between;
            margin: 1.25rem 0 .65rem;
        }

        .mini-heading {
            color: #F1EFEF;
            font-size: .9rem;
            font-weight: 850;
        }

        .mini-meta {
            color: #6E6B6D;
            font-size: .68rem;
        }

        .history-item {
            border: 1px solid #242424;
            border-radius: 14px;
            background: #111;
            padding: .75rem .85rem;
            display: flex;
            align-items: center;
            gap: .75rem;
            margin-bottom: .45rem;
        }

        .history-icon {
            width: 30px;
            height: 30px;
            min-width: 30px;
            display: grid;
            place-items: center;
            border-radius: 50%;
            background: var(--lavender);
            color: #090909;
            font-size: .7rem;
            font-weight: 900;
        }

        .history-title {
            color: #A7A3A5;
            font-size: .72rem;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        /* -------------------------------------------------
           STATUS + RESULTS
        ------------------------------------------------- */
        div[data-testid="stStatusWidget"] {
            background: #0D0D0D;
            border: 1px solid rgba(199,255,46,.16);
            border-radius: 18px;
        }

        div[data-testid="stAlert"] {
            border-radius: 16px;
            background: #101010;
            border: 1px solid var(--border);
        }

        .results-shell {
            margin-top: 2.1rem;
            padding: 1.35rem 1.45rem;
            border-radius: 25px;
            background:
                linear-gradient(
                    135deg,
                    rgba(199,255,46,.08),
                    rgba(185,154,244,.055) 50%,
                    rgba(245,169,200,.055)
                ),
                #090909;
            border: 1px solid var(--border);
        }

        .results-eyebrow {
            color: var(--lime);
            font-size: .66rem;
            font-weight: 900;
            letter-spacing: .1em;
            text-transform: uppercase;
        }

        .results-title {
            color: #F5F3F2;
            font-size: 1.45rem;
            font-weight: 850;
            letter-spacing: -.035em;
            margin-top: .3rem;
        }

        .results-topic {
            color: #858184;
            font-size: .75rem;
            margin-top: .3rem;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: .35rem;
            padding: .32rem;
            margin-top: .7rem;
            border: 1px solid #252525;
            border-radius: 16px;
            background: #0D0D0D;
        }

        .stTabs [data-baseweb="tab"] {
            padding: .55rem .9rem;
            border-radius: 12px;
            color: #999598;
        }

        .stTabs [aria-selected="true"] {
            background: var(--lime);
            color: #080808 !important;
            font-weight: 800;
        }

        .stTabs [data-baseweb="tab-highlight"],
        .stTabs [data-baseweb="tab-border"] {
            display: none;
        }

        /* Results navigation: tab-like segmented control */
        .st-key-result_view [data-testid="stSegmentedControl"] {
            width: 100%;
        }

        .st-key-result_view [data-testid="stSegmentedControl"] > div {
            width: 100%;
            gap: .35rem;
            padding: .32rem;
            border: 1px solid #252525;
            border-radius: 16px;
            background: #0D0D0D;
        }

        .st-key-result_view [data-testid="stSegmentedControl"] button {
            min-height: 42px;
            border-radius: 12px !important;
            color: #999598 !important;
            background: transparent !important;
            border: none !important;
            font-size: .82rem !important;
            font-weight: 650 !important;
        }

        .st-key-result_view [data-testid="stSegmentedControl"] button[aria-pressed="true"] {
            background: var(--lime) !important;
            color: #080808 !important;
            font-weight: 850 !important;
        }

        /* Read-aloud button lives on the far-right of the same row. */
        .st-key-read_aloud_corner button {
            min-height: 42px !important;
            border-radius: 13px !important;
            background: var(--lime) !important;
            color: #090909 !important;
            border: 1px solid transparent !important;
            font-weight: 900 !important;
            white-space: nowrap !important;
            box-shadow: 0 8px 24px rgba(199,255,46,.10);
        }

        .st-key-read_aloud_corner button:hover {
            color: #090909 !important;
            background: var(--lime-soft) !important;
            border-color: transparent !important;
            transform: translateY(-1px);
        }

        .compact-audio-note {
            color: #6F6B6E;
            font-size: .67rem;
            margin-top: .35rem;
        }

        div[data-testid="stMarkdownContainer"] a { color: var(--lime); }

        div[data-testid="stMarkdownContainer"] code {
            background: #171717;
            color: #E1C8FF;
        }

        .listen-card {
            margin-top: 1.25rem;
            padding: 1.15rem 1.2rem;
            border-radius: 22px;
            background:
                radial-gradient(circle at 93% 12%, rgba(245,169,200,.11), transparent 11rem),
                radial-gradient(circle at 10% 100%, rgba(185,154,244,.08), transparent 12rem),
                #0B0B0B;
            border: 1px solid rgba(245,169,200,.12);
        }

        .listen-icon {
            width: 37px;
            height: 37px;
            display: grid;
            place-items: center;
            border-radius: 50%;
            background: var(--pink);
            color: #090909;
            font-size: .92rem;
            font-weight: 900;
        }

        .listen-title {
            margin-top: .65rem;
            color: #F4F1F2;
            font-size: 1rem;
            font-weight: 850;
        }

        .listen-copy {
            margin-top: .25rem;
            color: #777477;
            font-size: .72rem;
            line-height: 1.5;
        }

        .ai-disclosure {
            margin-top: .5rem;
            color: #666265;
            font-size: .64rem;
        }

        .stDownloadButton > button {
            width: 100%;
            min-height: 47px;
            border-radius: 15px;
            background: #101010;
            color: #F1EFEF;
            border: 1px solid #292929;
            font-weight: 750;
        }

        .empty {
            margin-top: 1rem;
            padding: 1rem 1.1rem;
            border: 1px dashed #292929;
            border-radius: 17px;
            color: #777477;
            font-size: .75rem;
            background: #0B0B0B;
        }

        @media (max-width: 900px) {
            .st-key-buddy_panel { min-height: 540px; }
        }

        @media (max-width: 650px) {
            .online-pill { display: none; }
            .st-key-buddy_panel { border-radius: 26px; }
            .console-title { font-size: 2.25rem; }
        }
    </style>
    """
)


# =========================================================
# CONSTANTS
# =========================================================
EXAMPLE_TOPICS = [
    "How are autonomous AI agents changing software development?",
    "RAG vs fine-tuning: which approach is better for enterprise AI?",
    "What are the latest developments in multimodal AI systems?",
    "How is generative AI changing cybersecurity?",
    "What are the current challenges in AI alignment and safety?",
    "How is AI being used in healthcare diagnostics?",
]

VOICE_OPTIONS = {
    "Marin": "marin",
    "Cedar": "cedar",
    "Coral": "coral",
    "Nova": "nova",
    "Sage": "sage",
}

AUDIO_CACHE_DIR = Path(".generated_audio")
AUDIO_CACHE_DIR.mkdir(exist_ok=True)


# =========================================================
# OPENAI
# =========================================================
def get_openai_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets["OPENAI_API_KEY"]
        except Exception:
            api_key = None

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY was not found. Add it to your environment "
            "or .streamlit/secrets.toml."
        )

    return OpenAI(api_key=api_key)


# =========================================================
# GENERAL HELPERS
# =========================================================
def set_topic(topic: str):
    st.session_state.topic_input = topic


def request_research():
    """Route button clicks and Enter through one shared research trigger."""
    st.session_state.submit_requested = True


def surprise_topic():
    st.session_state.topic_input = random.choice(EXAMPLE_TOPICS)


def clear_research():
    st.session_state.research_state = None
    st.session_state.last_topic = ""
    st.session_state.tts_audio_path = None
    st.session_state.tts_audio_key = None


def to_text(value):
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if hasattr(value, "content"):
        return str(value.content)
    return str(value)


# =========================================================
# PDF EXPORT HELPERS
# =========================================================
def _register_pdf_fonts() -> dict[str, str]:
    """
    Register a Unicode-capable font family when one is available.

    This works on common Linux/Streamlit Cloud, Windows, and macOS setups.
    If none of the candidates exist, ReportLab's built-in Helvetica family
    is used as a safe fallback.
    """
    candidates = [
        {
            "regular": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "italic": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
            "bold_italic": "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
            "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        },
        {
            "regular": "C:/Windows/Fonts/arial.ttf",
            "bold": "C:/Windows/Fonts/arialbd.ttf",
            "italic": "C:/Windows/Fonts/ariali.ttf",
            "bold_italic": "C:/Windows/Fonts/arialbi.ttf",
            "mono": "C:/Windows/Fonts/consola.ttf",
        },
        {
            "regular": "/System/Library/Fonts/Supplemental/Arial.ttf",
            "bold": "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "italic": "/System/Library/Fonts/Supplemental/Arial Italic.ttf",
            "bold_italic": "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf",
            "mono": "/System/Library/Fonts/Supplemental/Courier New.ttf",
        },
    ]

    custom_regular = os.getenv("ORBIA_PDF_FONT")
    if custom_regular:
        candidates.insert(
            0,
            {
                "regular": custom_regular,
                "bold": os.getenv("ORBIA_PDF_FONT_BOLD", custom_regular),
                "italic": os.getenv("ORBIA_PDF_FONT_ITALIC", custom_regular),
                "bold_italic": os.getenv("ORBIA_PDF_FONT_BOLD_ITALIC", custom_regular),
                "mono": os.getenv("ORBIA_PDF_MONO_FONT", custom_regular),
            },
        )

    for family in candidates:
        regular_path = Path(family["regular"])
        if not regular_path.exists():
            continue

        try:
            paths = {
                key: Path(path) if Path(path).exists() else regular_path
                for key, path in family.items()
            }

            pdfmetrics.registerFont(TTFont("OrbiaPDF", str(paths["regular"])))
            pdfmetrics.registerFont(TTFont("OrbiaPDF-Bold", str(paths["bold"])))
            pdfmetrics.registerFont(TTFont("OrbiaPDF-Italic", str(paths["italic"])))
            pdfmetrics.registerFont(
                TTFont("OrbiaPDF-BoldItalic", str(paths["bold_italic"]))
            )
            pdfmetrics.registerFont(TTFont("OrbiaPDF-Mono", str(paths["mono"])))
            pdfmetrics.registerFontFamily(
                "OrbiaPDF",
                normal="OrbiaPDF",
                bold="OrbiaPDF-Bold",
                italic="OrbiaPDF-Italic",
                boldItalic="OrbiaPDF-BoldItalic",
            )

            return {
                "regular": "OrbiaPDF",
                "bold": "OrbiaPDF-Bold",
                "italic": "OrbiaPDF-Italic",
                "bold_italic": "OrbiaPDF-BoldItalic",
                "mono": "OrbiaPDF-Mono",
            }
        except Exception:
            continue

    return {
        "regular": "Helvetica",
        "bold": "Helvetica-Bold",
        "italic": "Helvetica-Oblique",
        "bold_italic": "Helvetica-BoldOblique",
        "mono": "Courier",
    }


PDF_FONTS = _register_pdf_fonts()


def _clean_pdf_text(text: str) -> str:
    """Remove control characters that can break ReportLab paragraphs."""
    text = to_text(text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", text)
    return text


def _inline_markdown_to_reportlab(text: str) -> str:
    """Convert the most common inline Markdown to ReportLab Paragraph markup."""
    text = _clean_pdf_text(text)
    placeholders: dict[str, str] = {}

    def preserve(value: str) -> str:
        token = f"ORBIAINLINE{len(placeholders)}TOKEN"
        placeholders[token] = value
        return token

    # Preserve Markdown links before escaping the rest of the line.
    def link_replacer(match: re.Match) -> str:
        label = html.escape(match.group(1), quote=False)
        url = html.escape(match.group(2), quote=True)
        return preserve(f'<a href="{url}" color="#4B6500">{label}</a>')

    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", link_replacer, text)

    # Preserve inline code before applying bold/italic substitutions.
    def code_replacer(match: re.Match) -> str:
        code = html.escape(match.group(1), quote=False)
        return preserve(
            f'<font name="{PDF_FONTS["mono"]}" backColor="#F1F1EE">{code}</font>'
        )

    text = re.sub(r"`([^`]+)`", code_replacer, text)
    text = html.escape(text, quote=False)

    # Basic Markdown emphasis.
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"__(.+?)__", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"(?<!_)_([^_\n]+?)_(?!_)", r"<i>\1</i>", text)

    for token, value in placeholders.items():
        text = text.replace(token, value)

    return text


def _split_markdown_table_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [cell.strip() for cell in line.split("|")]


def _is_markdown_table_separator(line: str) -> bool:
    cells = _split_markdown_table_row(line)
    if not cells:
        return False
    return all(bool(re.fullmatch(r":?-{3,}:?", cell.replace(" ", ""))) for cell in cells)


def _pdf_styles() -> dict[str, ParagraphStyle]:
    styles = getSampleStyleSheet()

    return {
        "title": ParagraphStyle(
            "OrbiaTitle",
            parent=styles["Title"],
            fontName=PDF_FONTS["bold"],
            fontSize=24,
            leading=29,
            alignment=TA_CENTER,
            spaceAfter=8,
            textColor=colors.HexColor("#111111"),
        ),
        "tagline": ParagraphStyle(
            "OrbiaTagline",
            parent=styles["Normal"],
            fontName=PDF_FONTS["regular"],
            fontSize=9.5,
            leading=13,
            alignment=TA_CENTER,
            spaceAfter=18,
            textColor=colors.HexColor("#666666"),
        ),
        "topic_label": ParagraphStyle(
            "OrbiaTopicLabel",
            parent=styles["Heading3"],
            fontName=PDF_FONTS["bold"],
            fontSize=9,
            leading=12,
            spaceBefore=4,
            spaceAfter=5,
            textColor=colors.HexColor("#587000"),
        ),
        "topic": ParagraphStyle(
            "OrbiaTopic",
            parent=styles["Normal"],
            fontName=PDF_FONTS["bold"],
            fontSize=13,
            leading=18,
            spaceAfter=17,
            textColor=colors.HexColor("#151515"),
        ),
        "h1": ParagraphStyle(
            "OrbiaH1",
            parent=styles["Heading1"],
            fontName=PDF_FONTS["bold"],
            fontSize=18,
            leading=23,
            spaceBefore=14,
            spaceAfter=8,
            textColor=colors.HexColor("#111111"),
        ),
        "h2": ParagraphStyle(
            "OrbiaH2",
            parent=styles["Heading2"],
            fontName=PDF_FONTS["bold"],
            fontSize=14,
            leading=18,
            spaceBefore=11,
            spaceAfter=6,
            textColor=colors.HexColor("#1B1B1B"),
        ),
        "h3": ParagraphStyle(
            "OrbiaH3",
            parent=styles["Heading3"],
            fontName=PDF_FONTS["bold"],
            fontSize=11.5,
            leading=15,
            spaceBefore=9,
            spaceAfter=5,
            textColor=colors.HexColor("#242424"),
        ),
        "body": ParagraphStyle(
            "OrbiaBody",
            parent=styles["BodyText"],
            fontName=PDF_FONTS["regular"],
            fontSize=9.6,
            leading=14.2,
            spaceAfter=7,
            textColor=colors.HexColor("#222222"),
            allowWidows=0,
            allowOrphans=0,
            splitLongWords=True,
        ),
        "bullet": ParagraphStyle(
            "OrbiaBullet",
            parent=styles["BodyText"],
            fontName=PDF_FONTS["regular"],
            fontSize=9.6,
            leading=14.2,
            leftIndent=14,
            firstLineIndent=-9,
            spaceAfter=4,
            textColor=colors.HexColor("#222222"),
            splitLongWords=True,
        ),
        "quote": ParagraphStyle(
            "OrbiaQuote",
            parent=styles["BodyText"],
            fontName=PDF_FONTS["italic"],
            fontSize=9.4,
            leading=14,
            leftIndent=13,
            rightIndent=8,
            borderWidth=0,
            spaceBefore=3,
            spaceAfter=8,
            textColor=colors.HexColor("#555555"),
        ),
        "code": ParagraphStyle(
            "OrbiaCode",
            parent=styles["Code"],
            fontName=PDF_FONTS["mono"],
            fontSize=7.7,
            leading=10.2,
            leftIndent=8,
            rightIndent=8,
            borderPadding=6,
            borderWidth=0.5,
            borderColor=colors.HexColor("#D7D7D2"),
            backColor=colors.HexColor("#F7F7F3"),
            spaceBefore=4,
            spaceAfter=9,
            splitLongWords=True,
        ),
        "table": ParagraphStyle(
            "OrbiaTable",
            parent=styles["BodyText"],
            fontName=PDF_FONTS["regular"],
            fontSize=7.8,
            leading=10.2,
            textColor=colors.HexColor("#222222"),
            splitLongWords=True,
        ),
        "table_header": ParagraphStyle(
            "OrbiaTableHeader",
            parent=styles["BodyText"],
            fontName=PDF_FONTS["bold"],
            fontSize=7.8,
            leading=10.2,
            textColor=colors.HexColor("#111111"),
            splitLongWords=True,
        ),
    }


def _markdown_to_pdf_flowables(markdown_text: str, styles: dict) -> list:
    """Convert Markdown-ish research output into ReportLab flowables."""
    text = _clean_pdf_text(markdown_text)
    if not text.strip():
        return [Paragraph("No content was returned.", styles["body"])]

    lines = text.split("\n")
    flowables = []
    paragraph_buffer: list[str] = []
    code_buffer: list[str] = []
    in_code_block = False
    index = 0

    def flush_paragraph():
        if paragraph_buffer:
            combined = " ".join(part.strip() for part in paragraph_buffer if part.strip())
            if combined:
                flowables.append(
                    Paragraph(_inline_markdown_to_reportlab(combined), styles["body"])
                )
            paragraph_buffer.clear()

    def flush_code():
        if code_buffer:
            escaped = html.escape("\n".join(code_buffer), quote=False)
            escaped = escaped.replace("\n", "<br/>").replace(" ", "&nbsp;")
            flowables.append(Paragraph(escaped, styles["code"]))
            code_buffer.clear()

    while index < len(lines):
        raw_line = lines[index]
        stripped = raw_line.strip()

        if stripped.startswith("```"):
            flush_paragraph()
            if in_code_block:
                flush_code()
                in_code_block = False
            else:
                in_code_block = True
            index += 1
            continue

        if in_code_block:
            code_buffer.append(raw_line)
            index += 1
            continue

        # Markdown table: header row followed by --- separator row.
        if (
            "|" in raw_line
            and index + 1 < len(lines)
            and _is_markdown_table_separator(lines[index + 1])
        ):
            flush_paragraph()
            header = _split_markdown_table_row(raw_line)
            index += 2
            rows = []

            while index < len(lines) and "|" in lines[index] and lines[index].strip():
                rows.append(_split_markdown_table_row(lines[index]))
                index += 1

            column_count = max([len(header)] + [len(row) for row in rows] or [1])
            if column_count == 0:
                continue

            def normalize(row: list[str]) -> list[str]:
                return row + [""] * (column_count - len(row))

            header = normalize(header)
            rows = [normalize(row) for row in rows]

            table_data = [
                [
                    Paragraph(_inline_markdown_to_reportlab(cell), styles["table_header"])
                    for cell in header
                ]
            ]
            for row in rows:
                table_data.append(
                    [
                        Paragraph(_inline_markdown_to_reportlab(cell), styles["table"])
                        for cell in row
                    ]
                )

            usable_width = A4[0] - 36 * mm
            col_widths = [usable_width / column_count] * column_count
            table = Table(
                table_data,
                colWidths=col_widths,
                repeatRows=1,
                hAlign="LEFT",
            )
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEF6D5")),
                        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CFCFC9")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 5),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                        ("TOPPADDING", (0, 0), (-1, -1), 4),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ]
                )
            )
            flowables.extend([table, Spacer(1, 8)])
            continue

        if not stripped:
            flush_paragraph()
            index += 1
            continue

        if re.fullmatch(r"-{3,}|\*{3,}|_{3,}", stripped):
            flush_paragraph()
            flowables.extend(
                [
                    Spacer(1, 4),
                    HRFlowable(
                        width="100%",
                        thickness=0.6,
                        color=colors.HexColor("#D0D0CB"),
                    ),
                    Spacer(1, 6),
                ]
            )
            index += 1
            continue

        heading = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if heading:
            flush_paragraph()
            level = len(heading.group(1))
            style_name = "h1" if level == 1 else "h2" if level == 2 else "h3"
            flowables.append(
                Paragraph(
                    _inline_markdown_to_reportlab(heading.group(2)),
                    styles[style_name],
                )
            )
            index += 1
            continue

        bullet = re.match(r"^[-*+]\s+(.+)$", stripped)
        if bullet:
            flush_paragraph()
            flowables.append(
                Paragraph(
                    f"•&nbsp;&nbsp;{_inline_markdown_to_reportlab(bullet.group(1))}",
                    styles["bullet"],
                )
            )
            index += 1
            continue

        numbered = re.match(r"^(\d+)[.)]\s+(.+)$", stripped)
        if numbered:
            flush_paragraph()
            flowables.append(
                Paragraph(
                    f"{numbered.group(1)}.&nbsp;&nbsp;"
                    f"{_inline_markdown_to_reportlab(numbered.group(2))}",
                    styles["bullet"],
                )
            )
            index += 1
            continue

        if stripped.startswith(">"):
            flush_paragraph()
            quote_text = stripped.lstrip(">").strip()
            flowables.append(
                Paragraph(_inline_markdown_to_reportlab(quote_text), styles["quote"])
            )
            index += 1
            continue

        paragraph_buffer.append(stripped)
        index += 1

    flush_paragraph()
    if code_buffer:
        flush_code()

    return flowables


def _draw_pdf_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D7D7D1"))
    canvas.setLineWidth(0.4)
    canvas.line(18 * mm, 14 * mm, A4[0] - 18 * mm, 14 * mm)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.setFont(PDF_FONTS["regular"], 7.5)
    canvas.drawString(
        18 * mm,
        9.5 * mm,
        "Orbia AI - Multi-agent research, orchestrated",
    )
    canvas.drawRightString(
        A4[0] - 18 * mm,
        9.5 * mm,
        f"Page {doc.page}",
    )
    canvas.restoreState()


@st.cache_data(show_spinner=False)
def create_research_pdf(
    title: str,
    topic: str,
    sections: tuple[tuple[str, str], ...],
) -> bytes:
    """Build and return a real PDF file as bytes for Streamlit downloads."""
    buffer = io.BytesIO()
    styles = _pdf_styles()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
        title=title,
        author="Orbia AI",
        subject=topic,
        creator="Orbia AI",
    )

    story = [
        Paragraph(html.escape(title, quote=False), styles["title"]),
        Paragraph(
            "Multi-agent research, orchestrated",
            styles["tagline"],
        ),
        Paragraph("RESEARCH TOPIC", styles["topic_label"]),
        Paragraph(_inline_markdown_to_reportlab(topic), styles["topic"]),
        HRFlowable(
            width="100%",
            thickness=0.8,
            color=colors.HexColor("#C7D97B"),
        ),
        Spacer(1, 10),
    ]

    for section_index, (section_title, section_text) in enumerate(sections):
        if section_index > 0:
            story.append(PageBreak())

        story.append(
            Paragraph(
                html.escape(section_title, quote=False),
                styles["h1"],
            )
        )
        story.extend(_markdown_to_pdf_flowables(section_text, styles))

    document.build(
        story,
        onFirstPage=_draw_pdf_footer,
        onLaterPages=_draw_pdf_footer,
    )

    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


def transcribe_voice(audio_bytes: bytes, mime_type: str) -> str:
    client = get_openai_client()

    extension = ".webm"
    if "wav" in mime_type:
        extension = ".wav"
    elif "mp4" in mime_type or "m4a" in mime_type:
        extension = ".m4a"
    elif "mpeg" in mime_type or "mp3" in mime_type:
        extension = ".mp3"

    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = f"spoken_topic{extension}"

    result = client.audio.transcriptions.create(
        model="gpt-transcribe",
        file=audio_file,
        prompt=(
            "This is a short research topic for Orbia AI. "
            "Preserve technical terms such as AI, RAG, LangChain, LLM, machine learning, "
            "cybersecurity, multimodal AI, and software development."
        ),
    )

    return result.text.strip()


# =========================================================
# ORB-INTEGRATED TWO-CLICK MICROPHONE COMPONENT
# =========================================================
#
# Click #1 on the orb:
#   - browser asks for microphone permission if needed
#   - MediaRecorder starts
#
# Click #2 on the orb:
#   - MediaRecorder stops
#   - audio is converted to Base64
#   - trigger is sent back to Python for transcription
#
# The microphone is built into the orb itself. There is no
# separate pulse/microphone button underneath the panel.
# =========================================================
if not hasattr(st, "components") or not hasattr(st.components, "v2"):
    st.error(
        "This voice-orb version needs a recent Streamlit release with "
        "Custom Components v2. Run: python -m pip install -U streamlit"
    )
    st.stop()


voice_recorder_component = st.components.v2.component(
    name="research_voice_orb",
    html="""
        <div class="voice-shell">
            <div class="orb-stage">
                <span class="orb-ring ring-outer"></span>
                <span class="orb-ring ring-middle"></span>
                <span class="orb-ring ring-inner"></span>

                <button
                    id="voice-button"
                    class="voice-orb"
                    type="button"
                    aria-label="Start voice recording"
                    title="Click to speak"
                >
                    <span class="orb-highlight"></span>
                </button>
            </div>

            <div id="voice-status">Tap the orb to speak</div>
            <div id="voice-hint">Tap the orb again to stop</div>
        </div>
    """,
    css="""
        .voice-shell {
            width: 100%;
            min-height: 304px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            overflow: visible;
            position: relative;
        }

        .orb-stage {
            width: 270px;
            height: 238px;
            position: relative;
            display: grid;
            place-items: center;
        }

        .orb-ring {
            position: absolute;
            left: 50%;
            top: 50%;
            border-radius: 50%;
            transform: translate(-50%, -50%);
            pointer-events: none;
            transition: border-color .2s ease, opacity .2s ease;
        }

        .ring-outer {
            width: 252px;
            height: 252px;
            border: 1px solid rgba(199,255,46,.08);
            animation: quietRing 4s ease-in-out infinite;
        }

        .ring-middle {
            width: 204px;
            height: 204px;
            border: 1px solid rgba(185,154,244,.08);
            animation: quietRing 4s ease-in-out .3s infinite;
        }

        .ring-inner {
            width: 158px;
            height: 158px;
            border: 1px solid rgba(245,169,200,.08);
            animation: quietRing 4s ease-in-out .6s infinite;
        }

        #voice-button {
            -webkit-appearance: none;
            appearance: none;
            border: 0;
            outline: 0;
            padding: 0;
        }

        .voice-orb {
            width: 196px;
            height: 196px;
            position: relative;
            display: grid;
            place-items: center;
            cursor: pointer;
            overflow: hidden;
            color: #F7F7F2;
            border-radius: 45% 55% 58% 42% / 54% 43% 57% 46%;
            background:
                radial-gradient(circle at 30% 23%, rgba(255,255,255,.88) 0%, rgba(255,255,255,.20) 7%, transparent 17%),
                radial-gradient(circle at 73% 30%, #B99AF4 0%, rgba(185,154,244,.50) 13%, transparent 31%),
                radial-gradient(circle at 27% 72%, #C7FF2E 0%, rgba(199,255,46,.20) 13%, transparent 31%),
                radial-gradient(circle at 74% 75%, #F5A9C8 0%, rgba(245,169,200,.28) 15%, transparent 34%),
                radial-gradient(circle at 52% 50%, #1F1F23 0%, #080808 63%);
            box-shadow:
                inset 14px 14px 30px rgba(255,255,255,.09),
                inset -18px -20px 35px rgba(0,0,0,.70),
                0 0 35px rgba(185,154,244,.22),
                0 0 65px rgba(199,255,46,.08);
            animation: orbMorph 9s ease-in-out infinite, orbFloat 4.5s ease-in-out infinite;
            transition: filter .18s ease, box-shadow .18s ease;
        }

        .voice-orb:hover {
            filter: brightness(1.08);
        }

        .voice-orb:focus-visible {
            box-shadow:
                inset 14px 14px 30px rgba(255,255,255,.09),
                inset -18px -20px 35px rgba(0,0,0,.70),
                0 0 0 2px rgba(199,255,46,.72),
                0 0 42px rgba(199,255,46,.20);
        }

        .orb-highlight {
            position: absolute;
            inset: 10px;
            border-radius: inherit;
            border: 1px solid rgba(255,255,255,.09);
            pointer-events: none;
        }

        .voice-orb.recording {
            box-shadow:
                inset 14px 14px 30px rgba(255,255,255,.09),
                inset -18px -20px 35px rgba(0,0,0,.70),
                0 0 42px rgba(245,169,200,.30),
                0 0 84px rgba(185,154,244,.15);
        }

        .orb-stage:has(.voice-orb.recording) .ring-outer,
        .orb-stage:has(.voice-orb.recording) .ring-middle,
        .orb-stage:has(.voice-orb.recording) .ring-inner {
            border-color: rgba(245,169,200,.32);
            animation: recordingRing 1.55s ease-in-out infinite;
        }

        .orb-stage:has(.voice-orb.recording) .ring-middle {
            animation-delay: .18s;
        }

        .orb-stage:has(.voice-orb.recording) .ring-inner {
            animation-delay: .36s;
        }

        #voice-status {
            margin-top: 4px;
            color: #A8A5A7;
            font-size: 11px;
            font-weight: 760;
            text-align: center;
            min-height: 14px;
        }

        #voice-status.recording-text {
            color: #F5A9C8;
        }

        #voice-hint {
            margin-top: 3px;
            color: #666266;
            font-size: 10px;
            text-align: center;
            opacity: 0;
            transition: opacity .18s ease;
            min-height: 12px;
        }

        #voice-hint.visible {
            opacity: 1;
        }

        @keyframes orbMorph {
            0%,100% {
                border-radius: 45% 55% 58% 42% / 54% 43% 57% 46%;
            }
            35% {
                border-radius: 60% 40% 47% 53% / 43% 61% 39% 57%;
            }
            68% {
                border-radius: 38% 62% 55% 45% / 60% 42% 58% 40%;
            }
        }

        @keyframes orbFloat {
            0%,100% { transform: translateY(0) rotate(0deg); }
            50% { transform: translateY(-7px) rotate(3deg); }
        }

        @keyframes quietRing {
            0%,100% { opacity: .48; transform: translate(-50%, -50%) scale(.98); }
            50% { opacity: 1; transform: translate(-50%, -50%) scale(1.025); }
        }

        @keyframes recordingRing {
            0%,100% { opacity: .38; transform: translate(-50%, -50%) scale(.96); }
            50% { opacity: 1; transform: translate(-50%, -50%) scale(1.06); }
        }
    """,
    js=r"""
        export default function(component) {
            const { parentElement, setTriggerValue } = component;

            const button = parentElement.querySelector("#voice-button");
            const status = parentElement.querySelector("#voice-status");
            const hint = parentElement.querySelector("#voice-hint");

            let mediaRecorder = null;
            let mediaStream = null;
            let chunks = [];
            let isStopping = false;

            const enterReadyKey = "research_voice_enter_ready";

            function setIdle(message = "Tap the orb to speak") {
                button.classList.remove("recording");
                status.classList.remove("recording-text");
                hint.classList.remove("visible");
                status.textContent = message;
                button.setAttribute("aria-label", "Start voice recording");
            }

            function setRecording() {
                button.classList.add("recording");
                status.classList.add("recording-text");
                hint.classList.add("visible");
                status.textContent = "Listening…";
                hint.textContent = "Tap the orb again to stop";
                button.setAttribute("aria-label", "Stop voice recording");
                sessionStorage.removeItem(enterReadyKey);
            }

            async function blobToBase64(blob) {
                const buffer = await blob.arrayBuffer();
                const bytes = new Uint8Array(buffer);
                let binary = "";
                const block = 0x8000;

                for (let i = 0; i < bytes.length; i += block) {
                    binary += String.fromCharCode(
                        ...bytes.subarray(i, Math.min(i + block, bytes.length))
                    );
                }

                return btoa(binary);
            }

            async function startRecording() {
                try {
                    status.textContent = "Requesting microphone…";
                    hint.classList.remove("visible");

                    mediaStream = await navigator.mediaDevices.getUserMedia({
                        audio: {
                            echoCancellation: true,
                            noiseSuppression: true,
                            autoGainControl: true
                        }
                    });

                    chunks = [];

                    let options = {};
                    if (MediaRecorder.isTypeSupported("audio/webm;codecs=opus")) {
                        options = { mimeType: "audio/webm;codecs=opus" };
                    } else if (MediaRecorder.isTypeSupported("audio/webm")) {
                        options = { mimeType: "audio/webm" };
                    }

                    mediaRecorder = new MediaRecorder(mediaStream, options);

                    mediaRecorder.ondataavailable = (event) => {
                        if (event.data && event.data.size > 0) {
                            chunks.push(event.data);
                        }
                    };

                    mediaRecorder.onerror = () => {
                        setIdle("Recording failed");
                    };

                    mediaRecorder.onstop = async () => {
                        try {
                            const mimeType =
                                mediaRecorder.mimeType ||
                                (chunks[0] && chunks[0].type) ||
                                "audio/webm";

                            const blob = new Blob(chunks, { type: mimeType });
                            const encoded = await blobToBase64(blob);

                            setIdle("Transcribing…");

                            // If focus remains on the orb, Enter should submit the
                            // transcribed topic instead of starting another recording.
                            sessionStorage.setItem(enterReadyKey, "1");

                            setTriggerValue("audio", {
                                base64: encoded,
                                mime_type: mimeType,
                                size: blob.size,
                                recorded_at: Date.now()
                            });
                        } catch (error) {
                            setIdle("Couldn't process audio");
                            console.error(error);
                        } finally {
                            if (mediaStream) {
                                mediaStream.getTracks().forEach(track => track.stop());
                            }
                            isStopping = false;
                        }
                    };

                    mediaRecorder.start(250);
                    setRecording();
                } catch (error) {
                    console.error(error);

                    if (error && error.name === "NotAllowedError") {
                        setIdle("Microphone permission denied");
                    } else {
                        setIdle("Microphone unavailable");
                    }
                }
            }

            function stopRecording() {
                if (
                    mediaRecorder &&
                    mediaRecorder.state === "recording" &&
                    !isStopping
                ) {
                    isStopping = true;
                    status.textContent = "Finishing recording…";
                    hint.classList.remove("visible");
                    mediaRecorder.stop();
                }
            }

            button.onclick = async () => {
                if (!mediaRecorder || mediaRecorder.state === "inactive") {
                    await startRecording();
                } else if (mediaRecorder.state === "recording") {
                    stopRecording();
                }
            };

            // ---------------------------------------------------------
            // ENTER-TO-RESEARCH FIX FOR VOICE TRANSCRIPTS
            // ---------------------------------------------------------
            // A voice transcript is written into Streamlit's text_input from
            // Python/session_state. Because the user did not physically type a
            // new character, Streamlit's text_input `on_change` does not fire
            // when Enter is pressed. Listen for Enter at the document level and
            // explicitly trigger the same Python submit path used by the button.
            //
            // We only use this fallback after a voice recording. If the user
            // manually edits the input, the normal Streamlit on_change path takes
            // over again.
            let hostDocument = parentElement.ownerDocument;

            try {
                if (
                    window.parent &&
                    window.parent !== window &&
                    window.parent.document
                ) {
                    hostDocument = window.parent.document;
                }
            } catch (_) {
                // Cross-origin access is not required; ownerDocument is enough
                // for Streamlit Components v2 when rendered in the app DOM.
            }

            function getResearchInput() {
                return hostDocument.querySelector(
                    '.st-key-research_input_box [data-testid="stTextInput"] input, ' +
                    '[data-testid="stTextInput"] input'
                );
            }

            function isResearchInput(target) {
                const input = getResearchInput();
                return Boolean(input && target === input);
            }

            function submitVoiceTopicFromEnter(event) {
                if (
                    event.key !== "Enter" ||
                    event.repeat ||
                    sessionStorage.getItem(enterReadyKey) !== "1" ||
                    (mediaRecorder && mediaRecorder.state === "recording")
                ) {
                    return;
                }

                const researchInput = getResearchInput();
                if (!researchInput || !researchInput.value.trim()) {
                    return;
                }

                const target = event.target;
                const targetIsResearchInput = isResearchInput(target);
                const targetIsOrb = target === button || button.contains(target);
                const targetIsPage =
                    target === hostDocument.body ||
                    target === hostDocument.documentElement;

                // Do not hijack Enter from unrelated buttons, selects, etc.
                if (!(targetIsResearchInput || targetIsOrb || targetIsPage)) {
                    return;
                }

                event.preventDefault();
                event.stopPropagation();

                sessionStorage.removeItem(enterReadyKey);
                setTriggerValue("submit", Date.now());
            }

            function clearVoiceEnterFallbackAfterTyping(event) {
                // A genuine user edit means Streamlit's normal text_input
                // on_change callback can handle Enter, so disable this fallback.
                if (isResearchInput(event.target) && event.isTrusted) {
                    sessionStorage.removeItem(enterReadyKey);
                }
            }

            function clearVoiceEnterFallbackAfterButtonClick(event) {
                // If the user uses a normal Streamlit button instead, don't leave
                // a stale voice-Enter flag around for a later key press.
                const clickedButton =
                    event.target && event.target.closest
                        ? event.target.closest("button")
                        : null;

                if (clickedButton && !button.contains(clickedButton)) {
                    sessionStorage.removeItem(enterReadyKey);
                }
            }

            hostDocument.addEventListener(
                "keydown",
                submitVoiceTopicFromEnter,
                true
            );
            hostDocument.addEventListener(
                "input",
                clearVoiceEnterFallbackAfterTyping,
                true
            );
            hostDocument.addEventListener(
                "click",
                clearVoiceEnterFallbackAfterButtonClick,
                true
            );

            setIdle();

            return () => {
                try {
                    hostDocument.removeEventListener(
                        "keydown",
                        submitVoiceTopicFromEnter,
                        true
                    );
                    hostDocument.removeEventListener(
                        "input",
                        clearVoiceEnterFallbackAfterTyping,
                        true
                    );
                    hostDocument.removeEventListener(
                        "click",
                        clearVoiceEnterFallbackAfterButtonClick,
                        true
                    );

                    if (mediaRecorder && mediaRecorder.state === "recording") {
                        mediaRecorder.stop();
                    }
                    if (mediaStream) {
                        mediaStream.getTracks().forEach(track => track.stop());
                    }
                } catch (_) {}
            };
        }
    """,
)


# Tiny helper used only after a fresh voice transcription. It puts keyboard
# focus into the Streamlit research input so pressing Enter immediately works.
focus_topic_input_component = st.components.v2.component(
    name="focus_research_topic_input",
    html='<div class="focus-helper" aria-hidden="true"></div>',
    css="""
        .focus-helper {
            width: 0;
            height: 0;
            overflow: hidden;
        }
    """,
    js=r"""
        export default function(component) {
            const doc = component.parentElement.ownerDocument;
            let cancelled = false;
            let attempts = 0;

            function focusResearchInput() {
                if (cancelled) return;

                const input = doc.querySelector('[data-testid="stTextInput"] input');

                if (input) {
                    try {
                        input.focus({ preventScroll: true });
                    } catch (_) {
                        input.focus();
                    }

                    try {
                        const end = input.value.length;
                        input.setSelectionRange(end, end);
                    } catch (_) {}

                    return;
                }

                attempts += 1;
                if (attempts < 20) {
                    setTimeout(focusResearchInput, 50);
                }
            }

            setTimeout(focusResearchInput, 0);

            return () => {
                cancelled = true;
            };
        }
    """,
)


# =========================================================
# TTS HELPERS
# =========================================================
def clean_text_for_speech(text: str) -> str:
    if not text:
        return ""

    cleaned = text

    cleaned = re.sub(r"```.*?```", " ", cleaned, flags=re.DOTALL)
    cleaned = cleaned.replace("`", "")
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = re.sub(r"https?://\S+", "", cleaned)
    cleaned = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", cleaned)
    cleaned = re.sub(r"(?m)^\s*[-*+]\s+", "", cleaned)
    cleaned = re.sub(r"(?m)^\s*\d+\.\s+", "", cleaned)
    cleaned = cleaned.replace("**", "").replace("__", "")
    cleaned = cleaned.replace("*", "").replace("_", "")
    cleaned = re.sub(r"(?m)^\s*---+\s*$", " ", cleaned)
    cleaned = cleaned.replace("|", ". ")
    cleaned = re.sub(r"\s+", " ", cleaned)

    return cleaned.strip()


def chunk_for_tts(text: str, max_chars: int = 3200) -> list[str]:
    """
    Keep each chunk safely under the speech endpoint's text limit.
    """
    text = clean_text_for_speech(text)

    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks = []
    current = ""

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        if len(sentence) > max_chars:
            if current:
                chunks.append(current.strip())
                current = ""

            for start in range(0, len(sentence), max_chars):
                piece = sentence[start : start + max_chars].strip()
                if piece:
                    chunks.append(piece)

            continue

        candidate = f"{current} {sentence}".strip()

        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                chunks.append(current.strip())
            current = sentence

    if current:
        chunks.append(current.strip())

    return chunks


def merge_wav_files_streaming(
    source_paths: list[Path],
    output_path: Path,
    frames_per_read: int = 8192,
) -> Path:
    """
    Merge WAV files without loading an entire chunk—or the final audio—into RAM.

    This specifically avoids:
        current.readframes(current.getnframes())

    which caused the MemoryError in the previous version.
    """
    if not source_paths:
        raise ValueError("No narration chunks were generated.")

    with wave.open(str(source_paths[0]), "rb") as first:
        nchannels = first.getnchannels()
        sampwidth = first.getsampwidth()
        framerate = first.getframerate()
        comptype = first.getcomptype()
        compname = first.getcompname()

    temp_output = output_path.with_suffix(".part.wav")

    try:
        with wave.open(str(temp_output), "wb") as merged:
            merged.setnchannels(nchannels)
            merged.setsampwidth(sampwidth)
            merged.setframerate(framerate)
            merged.setcomptype(comptype, compname)

            for source_path in source_paths:
                with wave.open(str(source_path), "rb") as current:
                    if (
                        current.getnchannels() != nchannels
                        or current.getsampwidth() != sampwidth
                        or current.getframerate() != framerate
                    ):
                        raise RuntimeError(
                            "Narration chunks were generated with incompatible WAV settings."
                        )

                    # IMPORTANT: bounded reads, not the entire file at once.
                    while True:
                        frame_block = current.readframes(frames_per_read)

                        if not frame_block:
                            break

                        merged.writeframesraw(frame_block)

        temp_output.replace(output_path)

    finally:
        if temp_output.exists():
            try:
                temp_output.unlink()
            except OSError:
                pass

    return output_path


def narration_cache_key(text: str, voice: str, selection: str) -> str:
    raw = f"{voice}|{selection}|{text}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def synthesize_speech_to_file(
    text: str,
    voice: str,
    selection: str,
) -> Path:
    chunks = chunk_for_tts(text)

    if not chunks:
        raise ValueError("There is no text available to read aloud.")

    cache_key = narration_cache_key(text, voice, selection)
    output_path = AUDIO_CACHE_DIR / f"{cache_key}.wav"

    # Re-use the completed narration if the same report + voice is requested again.
    if output_path.exists() and output_path.stat().st_size > 44:
        return output_path

    client = get_openai_client()

    with tempfile.TemporaryDirectory(prefix="research_tts_") as temp_dir:
        temp_dir_path = Path(temp_dir)
        chunk_paths = []

        for index, chunk in enumerate(chunks):
            chunk_path = temp_dir_path / f"segment_{index:03}.wav"

            with client.audio.speech.with_streaming_response.create(
                model="gpt-4o-mini-tts",
                voice=voice,
                input=chunk,
                instructions=(
                    "Read this research material clearly and naturally. "
                    "Use a calm, polished, informative narration style. "
                    "Keep a comfortable listening pace and use natural pauses."
                ),
                response_format="wav",
            ) as response:
                response.stream_to_file(chunk_path)

            if not chunk_path.exists() or chunk_path.stat().st_size <= 44:
                raise RuntimeError(
                    f"Narration segment {index + 1} was empty."
                )

            chunk_paths.append(chunk_path)

        merge_wav_files_streaming(
            source_paths=chunk_paths,
            output_path=output_path,
        )

    return output_path


def cleanup_old_audio_cache(max_files: int = 12):
    """
    Prevent local narration files from accumulating forever.
    """
    try:
        files = sorted(
            AUDIO_CACHE_DIR.glob("*.wav"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )

        for old_file in files[max_files:]:
            try:
                old_file.unlink()
            except OSError:
                pass
    except OSError:
        pass


cleanup_old_audio_cache()


# =========================================================
# SESSION STATE
# =========================================================
defaults = {
    "research_state": None,
    "last_topic": "",
    "topic_input": "",
    "research_history": [],
    "last_voice_hash": None,
    "last_voice_submit": None,
    "voice_transcript": "",
    "focus_topic_input": False,
    "submit_requested": False,
    "tts_audio_path": None,
    "tts_audio_key": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# NAV
# =========================================================
st.html(
    """
    <div class="nav">
        <div class="brand">
            <div class="brand-mark">AI</div>
            <div>
                <div class="brand-name">Orbia AI</div>
                <div class="brand-meta">Multi-agent research, orchestrated</div>
            </div>
        </div>

        <div class="online-pill">
            <span class="online-dot"></span>
            4 research agents online
        </div>
    </div>
    """
)


# =========================================================
# MAIN TWO-COLUMN EXPERIENCE
# =========================================================
left, right = st.columns([0.86, 1.14], gap="large")


# ------------------------- LEFT ---------------------------
with left:
    with st.container(key="buddy_panel"):
        st.html(
            """
            <div class="buddy-top">
                <div class="buddy-label">Research Buddy</div>

                <div class="status-line">
                    <span class="status-dot"></span>
                    Voice ready
                </div>
            </div>
            """
        )

        # The orb itself is now the microphone control.
        voice_result = voice_recorder_component(
            key="voice_orb_recorder",
            width="stretch",
        )

        voice_payload = getattr(voice_result, "audio", None)
        voice_submit_signal = getattr(voice_result, "submit", None)

        if voice_payload:
            try:
                encoded_audio = voice_payload.get("base64", "")
                mime_type = voice_payload.get("mime_type", "audio/webm")

                if encoded_audio:
                    audio_bytes = base64.b64decode(encoded_audio)
                    voice_hash = hashlib.sha256(audio_bytes).hexdigest()

                    if voice_hash != st.session_state.last_voice_hash:
                        with st.spinner("Turning your voice into a research topic…"):
                            transcript = transcribe_voice(
                                audio_bytes=audio_bytes,
                                mime_type=mime_type,
                            )

                        st.session_state.voice_transcript = transcript
                        st.session_state.last_voice_hash = voice_hash

                        # Update the real Streamlit widget state before it is mounted.
                        st.session_state.topic_input = transcript

                        # Focus the research box once it mounts on the right. This is
                        # what makes Enter work immediately after voice transcription.
                        st.session_state.focus_topic_input = True

            except Exception as error:
                st.error("I couldn't understand that recording.")
                st.exception(error)

        # Extra keyboard path: if focus stayed on the orb, Enter also requests
        # research instead of starting another recording.
        if (
            voice_submit_signal
            and voice_submit_signal != st.session_state.last_voice_submit
        ):
            st.session_state.last_voice_submit = voice_submit_signal
            st.session_state.submit_requested = True

        st.html(
            """
            <div class="buddy-copy">
                One question in.<br>
                <span>A researched answer out.</span>
            </div>

            <div class="buddy-one-liner">
                A multi-agent AI system that searches, reads, writes and critiques
                research for you. Tap the orb to speak.
            </div>
            """
        )

        if st.session_state.voice_transcript:
            safe_transcript = html.escape(st.session_state.voice_transcript)
            st.html(
                f"""
                <div class="voice-result">
                    <strong>✓ Voice topic captured</strong><br>
                    {safe_transcript}
                </div>
                """
            )


# ------------------------- RIGHT --------------------------
with right:
    st.html(
        """
        <div class="console-head">
            <div class="console-kicker">Welcome to your AI research workspace ✦</div>

            <div class="console-title">
                What would you like the <strong>agents</strong> to research today?
            </div>

            <div class="console-sub">
                Choose a starting point, type a question, or tap the glowing
                orb once to record and again to stop.
            </div>
        </div>
        """
    )

    quick1, quick2, quick3 = st.columns([1.28, 1, 1])

    with quick1:
        with st.container(key="lime_quick"):
            st.button(
                "↗  AI Agents\n\nResearch the latest agent systems",
                key="quick_agents",
                use_container_width=True,
                on_click=set_topic,
                args=(EXAMPLE_TOPICS[0],),
            )

    with quick2:
        with st.container(key="lavender_quick"):
            st.button(
                "↗  RAG vs Fine-tuning",
                key="quick_rag",
                use_container_width=True,
                on_click=set_topic,
                args=(EXAMPLE_TOPICS[1],),
            )

    with quick3:
        with st.container(key="pink_quick"):
            st.button(
                "↗  Multimodal AI",
                key="quick_multi",
                use_container_width=True,
                on_click=set_topic,
                args=(EXAMPLE_TOPICS[2],),
            )

    st.button(
        "✦  Surprise me with a research topic",
        key="surprise_me",
        use_container_width=True,
        on_click=surprise_topic,
    )

    with st.container(key="research_input_box"):
        topic = st.text_input(
            "Research question",
            key="topic_input",
            placeholder="Ask a detailed question or speak into the orb...",
            on_change=request_research,
        )

        with st.container(key="research_submit"):
            st.button(
                "Start researching  ↗",
                key="start_research",
                type="primary",
                use_container_width=True,
                on_click=request_research,
            )

        # After a voice transcription, put focus here once so Enter works
        # immediately without the user clicking inside the text box first.
        if st.session_state.focus_topic_input:
            focus_topic_input_component(
                key=f"focus_topic_{st.session_state.last_voice_hash or 'voice'}",
                width="stretch",
            )
            st.session_state.focus_topic_input = False

    st.html(
        """
        <div class="mini-heading-row">
            <div class="mini-heading">History</div>
            <div class="mini-meta">Recent topics</div>
        </div>
        """
    )

    history = st.session_state.research_history[-3:][::-1]

    if history:
        for index, history_topic in enumerate(history):
            safe_history = html.escape(history_topic)

            st.html(
                f"""
                <div class="history-item">
                    <div class="history-icon">{index + 1:02}</div>
                    <div class="history-title">{safe_history}</div>
                </div>
                """
            )

            st.button(
                f"Use again · {history_topic[:46]}"
                f"{'…' if len(history_topic) > 46 else ''}",
                key=f"history_{index}_{abs(hash(history_topic))}",
                use_container_width=True,
                on_click=set_topic,
                args=(history_topic,),
            )
    else:
        st.html(
            """
            <div class="empty">
                Your recent research topics will appear here after your first run.
            </div>
            """
        )


# =========================================================
# RUN RESEARCH PIPELINE
# =========================================================
run_requested = bool(st.session_state.submit_requested)
st.session_state.submit_requested = False

if run_requested:
    # Read directly from session_state so typed input, voice input, the button,
    # and Enter all use the exact same source of truth.
    clean_topic = st.session_state.topic_input.strip()

    if not clean_topic:
        st.warning("Enter a research question before starting.")
    else:
        try:
            with st.status(
                "Your research team is working...",
                expanded=True,
            ) as status:
                st.write(
                    "🔎 Search Agent · discovering recent and relevant information"
                )
                st.write(
                    "📖 Reader Agent · extracting deeper context from selected sources"
                )
                st.write(
                    "✍️ Writer Chain · synthesizing the research into a structured report"
                )
                st.write(
                    "🧠 Critic Chain · reviewing the report for quality and weaknesses"
                )

                result = run_research_pipeline(clean_topic)

                st.session_state.research_state = result
                st.session_state.last_topic = clean_topic

                st.session_state.tts_audio_path = None
                st.session_state.tts_audio_key = None

                if clean_topic in st.session_state.research_history:
                    st.session_state.research_history.remove(clean_topic)

                st.session_state.research_history.append(clean_topic)
                st.session_state.research_history = (
                    st.session_state.research_history[-8:]
                )

                status.update(
                    label="Research complete ✦",
                    state="complete",
                    expanded=False,
                )

        except Exception as error:
            st.session_state.research_state = None
            st.error("The research pipeline failed.")
            st.exception(error)


# =========================================================
# RESULTS
# =========================================================
state = st.session_state.research_state

if state:
    search_results = to_text(state.get("search_results"))
    scraped_content = to_text(state.get("scraped_content"))
    report = to_text(state.get("report"))
    feedback = to_text(state.get("feedback"))

    safe_topic = html.escape(st.session_state.last_topic)

    st.html(
        f"""
        <div class="results-shell">
            <div class="results-eyebrow">Research complete</div>
            <div class="results-title">Your research workspace</div>
            <div class="results-topic">{safe_topic}</div>
        </div>
        """
    )

    # -----------------------------------------------------
    # RESULT VIEW ROW + READ ALOUD AT FAR RIGHT
    # -----------------------------------------------------
    result_row_left, result_row_right = st.columns(
        [5.6, 1.25],
        gap="small",
        vertical_alignment="center",
    )

    with result_row_left:
        active_result_view = st.segmented_control(
            "Research result section",
            options=[
                "Final Report",
                "Critic Feedback",
                "Search Results",
                "Scraped Content",
            ],
            default="Final Report",
            required=True,
            key="result_view",
            label_visibility="collapsed",
            width="stretch",
        )

    if not active_result_view:
        active_result_view = "Final Report"

    result_sources = {
        "Final Report": report,
        "Critic Feedback": feedback,
        "Search Results": search_results,
        "Scraped Content": scraped_content,
    }

    active_result_text = result_sources.get(active_result_view, "")
    selected_voice = "marin"

    with result_row_right:
        with st.container(key="read_aloud_corner"):
            read_aloud_clicked = st.button(
                "🔊 Read aloud",
                key="read_aloud",
                use_container_width=True,
                help=f"Listen to {active_result_view.lower()}",
            )

    expected_audio_key = narration_cache_key(
        active_result_text,
        selected_voice,
        active_result_view,
    )

    if read_aloud_clicked:
        if not active_result_text.strip():
            st.warning(
                f"There is no {active_result_view.lower()} available to narrate."
            )
        else:
            try:
                with st.status(
                    f"Creating narration for {active_result_view}...",
                    expanded=True,
                ) as voice_status:
                    narration_chunks = chunk_for_tts(active_result_text)

                    st.write(
                        f"Preparing {len(narration_chunks)} narration "
                        f"{'segment' if len(narration_chunks) == 1 else 'segments'}…"
                    )

                    audio_path = synthesize_speech_to_file(
                        text=active_result_text,
                        voice=selected_voice,
                        selection=active_result_view,
                    )

                    st.session_state.tts_audio_path = str(audio_path)
                    st.session_state.tts_audio_key = expected_audio_key

                    voice_status.update(
                        label="Narration ready ♪",
                        state="complete",
                        expanded=False,
                    )

            except Exception as error:
                st.session_state.tts_audio_path = None
                st.session_state.tts_audio_key = None
                st.error("I couldn't generate the narration.")
                st.exception(error)

    # Compact player directly under the result controls.
    if (
        st.session_state.tts_audio_path
        and st.session_state.tts_audio_key == expected_audio_key
    ):
        audio_path = Path(st.session_state.tts_audio_path)

        if audio_path.exists():
            st.audio(
                str(audio_path),
                format="audio/wav",
                autoplay=True,
                width="stretch",
            )
            st.html(
                """
                <div class="compact-audio-note">
                    AI-generated narration · pause, resume, or replay using the audio controls.
                </div>
                """
            )

    # -----------------------------------------------------
    # ACTIVE RESULT CONTENT
    # -----------------------------------------------------
    if active_result_text:
        st.markdown(active_result_text)
    else:
        st.info(f"No {active_result_view.lower()} was returned.")

    st.divider()

    # Build REAL PDF bytes instead of downloading the raw Markdown strings.
    report_pdf = create_research_pdf(
        title="Orbia AI Research Report",
        topic=st.session_state.last_topic,
        sections=(("Final Report", report),),
    )

    full_research_pdf = create_research_pdf(
        title="Orbia AI Full Research",
        topic=st.session_state.last_topic,
        sections=(
            ("Final Report", report),
            ("Critic Feedback", feedback),
            ("Search Results", search_results),
            ("Scraped Content", scraped_content),
        ),
    )

    d1, d2, d3 = st.columns([1, 1, .72])

    with d1:
        st.download_button(
            "↓  Download report",
            data=report_pdf,
            file_name="research_report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    with d2:
        st.download_button(
            "↓  Download full research",
            data=full_research_pdf,
            file_name="full_research.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    with d3:
        st.button(
            "＋  New research",
            key="new_research",
            use_container_width=True,
            on_click=clear_research,
        )

else:
    st.html(
        """
        <div class="empty">
            Your final report, critic feedback, search results and scraped source
            content will appear here after the agents finish researching.
        </div>
        """
    )