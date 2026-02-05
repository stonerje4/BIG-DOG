"""
Date Inspector tab: pick a date, see match list / scraped / parsed status and gaps.
"""

import streamlit as st
import pandas as pd
from datetime import date, datetime
from dashboard.data_loader import (
    get_match_list_for_date,
    count_scraped_jsons,
    get_parsed_ids_for_month,
    list_available_match_list_dates,
)
from dashboard.gap_detector import detect_gaps


def _status_badge(ok: bool) -> str:
    if ok:
        return '<span style="color:#00ff41; font-weight:bold;">FOUND</span>'
    return '<span style="color:#ff4444; font-weight:bold;">MISSING</span>'


def _bool_icon(val: bool) -> str:
    if val:
        return "OK"
    return "MISSING"


def render_inspector():
    st.markdown("## Date Inspector")
    st.markdown("Select a date to check data completeness.")
    st.markdown("---")

    # ── Show available match list dates ──
    available = list_available_match_list_dates()
    if available:
        st.caption(f"Match lists available for: {', '.join(available)}")

    # ── Date picker ──
    selected = st.date_input(
        "Select date",
        value=date(2025, 8, 23),
        min_value=date(2023, 8, 1),
        max_value=date.today(),
        key="inspector_date",
    )
    date_str = selected.strftime("%Y-%m-%d")

    st.markdown("---")

    # ── Run gap detection ──
    report = detect_gaps(date_str)

    # ── Status metrics ──
    c1, c2, c3 = st.columns(3)

    # Match list status
    if report.match_list_exists:
        c1.metric("Match List", f"{len(report.expected)} matches")
    else:
        c1.metric("Match List", "NOT FOUND")
        st.info(
            f"No `matchDetails-{date_str}.json` found. "
            "Use the Auto-Fix tab to fetch the match list, or run the scraper manually."
        )
        return

    # Scraped JSONs
    scraped_count = len(report.scraped_ids & set(report.expected.keys()))
    expected_count = len(report.expected)
    c2.metric("Scraped JSONs", f"{scraped_count} / {expected_count}")

    # Parsed to CSV
    parsed_count = len(report.parsed_ids & set(report.expected.keys()))
    c3.metric("Parsed to CSV", f"{parsed_count} / {expected_count}")

    # ── Summary line ──
    missing_total = len(report.missing_scrape) + len(report.missing_parse)
    if missing_total == 0:
        st.success(f"**COMPLETE** — All {expected_count} matches scraped and parsed.")
    else:
        parts = []
        if report.missing_scrape:
            parts.append(f"{len(report.missing_scrape)} not scraped")
        if report.missing_parse:
            parts.append(f"{len(report.missing_parse)} not parsed")
        st.warning(f"**{missing_total} GAPS** — {', '.join(parts)}")

    st.markdown("---")

    # ── Per-match detail table ──
    st.markdown("### Match Details")

    if report.details:
        detail_df = pd.DataFrame(report.details)
        detail_df["Scraped"] = detail_df["Scraped"].map(_bool_icon)
        detail_df["Parsed"] = detail_df["Parsed"].map(_bool_icon)

        st.dataframe(
            detail_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "mapStatsId": st.column_config.TextColumn("Map Stats ID", width="small"),
                "Match": st.column_config.TextColumn("Match"),
                "Scraped": st.column_config.TextColumn("Scraped", width="small"),
                "Parsed": st.column_config.TextColumn("Parsed", width="small"),
            },
        )

    # Save date to session state for autofix tab
    st.session_state["inspector_date_str"] = date_str
    st.session_state["inspector_report"] = report
