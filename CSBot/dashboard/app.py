"""
CS2 Data Pipeline Dashboard
============================
Streamlit app for monitoring data health, detecting gaps, and auto-fixing missing matches.

Run with:  streamlit run CSBot/dashboard/app.py
"""

import sys
import os

# Ensure project root is on path so `import config` and `from parsing import ...` work
_project_root = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.abspath(_project_root))

import streamlit as st

# ── Page config (must be first Streamlit call) ──
st.set_page_config(
    page_title="CS2 Data Pipeline",
    page_icon="\U0001F3AF",  # dart/crosshair emoji
    layout="wide",
    initial_sidebar_state="expanded",
)

from dashboard.theme import apply_cs2_theme, render_sidebar_header, status_dot
from dashboard.scraper_bridge import check_node_available, check_hltv_package, check_flaresolverr
from dashboard.components.overview import render_overview
from dashboard.components.inspector import render_inspector
from dashboard.components.autofix import render_autofix


def main():
    # ── Apply CS2 theme ──
    apply_cs2_theme()
    render_sidebar_header()

    # ── System status checks ──
    node_ok = check_node_available()
    hltv_ok = check_hltv_package()
    flare_ok = check_flaresolverr()

    st.sidebar.markdown("### System Status")
    st.sidebar.markdown(
        f"{status_dot(node_ok)} Node.js &nbsp;&nbsp;"
        f"{status_dot(hltv_ok)} HLTV pkg &nbsp;&nbsp;"
        f"{status_dot(flare_ok)} FlareSolverr",
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("---")

    # ── Navigation ──
    page = st.sidebar.radio(
        "Navigation",
        ["Data Overview", "Date Inspector", "Auto-Fix"],
        label_visibility="collapsed",
    )

    st.sidebar.markdown("---")
    st.sidebar.caption("CS2 Data Pipeline v1.0")

    # ── Render selected page ──
    if page == "Data Overview":
        render_overview()
    elif page == "Date Inspector":
        render_inspector()
    elif page == "Auto-Fix":
        render_autofix(
            node_available=node_ok,
            flaresolverr_available=flare_ok,
        )


if __name__ == "__main__":
    main()
