"""
CS2-themed Streamlit styling.
Dark background, orange/amber accents, uppercase headers.
"""

import streamlit as st


# ── Color palette ──
BG_DARK = "#0f0f1a"
BG_SURFACE = "#16213e"
ACCENT = "#ff6b00"
ACCENT_GOLD = "#ffa500"
TEXT = "#e0e0e0"
TEXT_DIM = "#8892a0"
SUCCESS = "#00ff41"
DANGER = "#ff4444"
CT_BLUE = "#5b9bd5"
T_GOLD = "#d4a843"


def apply_cs2_theme():
    """Inject CS2 dark theme CSS into the Streamlit app."""
    st.markdown("""
    <style>
    /* ── Import font ── */
    @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&display=swap');

    /* ── Main background ── */
    .stApp {
        background-color: #0f0f1a;
        color: #e0e0e0;
        font-family: 'Rajdhani', 'Segoe UI', sans-serif;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background-color: #1a1a2e;
        border-right: 2px solid #ff6b0060;
    }
    section[data-testid="stSidebar"] .stRadio label {
        color: #e0e0e0;
        font-family: 'Rajdhani', sans-serif;
        font-size: 1.05rem;
        letter-spacing: 1px;
    }

    /* ── Headers ── */
    h1, h2, h3 {
        color: #ff6b00 !important;
        font-family: 'Rajdhani', 'Arial Black', sans-serif !important;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    h1 { font-size: 2.2rem !important; }

    /* ── Metric cards ── */
    div[data-testid="stMetric"] {
        background-color: #16213e;
        border: 1px solid #ff6b0040;
        border-radius: 8px;
        padding: 16px 20px;
    }
    div[data-testid="stMetricValue"] {
        color: #ffa500 !important;
        font-family: 'Rajdhani', sans-serif !important;
        font-weight: 700 !important;
    }
    div[data-testid="stMetricLabel"] {
        color: #8892a0 !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-size: 0.85rem !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        background-color: #ff6b00 !important;
        color: #0f0f1a !important;
        font-weight: 700 !important;
        border: none !important;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-family: 'Rajdhani', sans-serif !important;
        font-size: 1rem !important;
        border-radius: 4px !important;
        padding: 0.5rem 1.5rem !important;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #ffa500 !important;
        color: #0f0f1a !important;
        box-shadow: 0 0 15px #ff6b0060;
    }

    /* ── Dataframes ── */
    .stDataFrame {
        border: 1px solid #ff6b0030;
        border-radius: 4px;
    }
    .stDataFrame [data-testid="stDataFrameResizable"] {
        background-color: #16213e;
    }

    /* ── Date input ── */
    .stDateInput input {
        background-color: #16213e !important;
        color: #e0e0e0 !important;
        border: 1px solid #ff6b0040 !important;
    }

    /* ── Progress bar ── */
    .stProgress > div > div > div {
        background-color: #ff6b00 !important;
    }

    /* ── Dividers ── */
    hr {
        border-color: #ff6b0030 !important;
    }

    /* ── Radio buttons ── */
    .stRadio > div {
        gap: 0.3rem;
    }

    /* ── Status indicators ── */
    .status-ok { color: #00ff41; font-weight: bold; }
    .status-missing { color: #ff4444; font-weight: bold; }
    .status-partial { color: #ffa500; font-weight: bold; }
    .status-dot { font-size: 1.2rem; }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-track { background: #0f0f1a; }
    ::-webkit-scrollbar-thumb { background: #ff6b0060; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #ff6b00; }

    /* ── Selectbox / multiselect ── */
    .stSelectbox > div > div {
        background-color: #16213e !important;
        color: #e0e0e0 !important;
    }

    /* ── Tab styling ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #8892a0;
        font-family: 'Rajdhani', sans-serif;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stTabs [aria-selected="true"] {
        color: #ff6b00 !important;
        border-bottom-color: #ff6b00 !important;
    }
    </style>
    """, unsafe_allow_html=True)


def render_sidebar_header():
    """Render the CS2-branded sidebar header."""
    st.sidebar.markdown("""
    <div style="text-align:center; padding: 20px 0 10px 0;">
        <div style="font-size: 3rem; line-height: 1; letter-spacing: 6px;
                    color: #ff6b00; font-family: 'Rajdhani', sans-serif; font-weight: 700;">
            CS2
        </div>
        <div style="font-size: 0.85rem; letter-spacing: 4px; color: #ffa500;
                    font-family: 'Rajdhani', sans-serif; margin-top: 2px;">
            DATA PIPELINE
        </div>
        <hr style="border-color: #ff6b0040; margin: 15px 0 10px 0;">
    </div>
    """, unsafe_allow_html=True)


def status_dot(ok: bool) -> str:
    """Return a colored dot HTML string."""
    color = SUCCESS if ok else DANGER
    return f'<span style="color:{color}; font-size:1.1rem;">&#9679;</span>'
