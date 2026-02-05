"""
Data Overview tab: stats on existing data, games per month chart, monthly breakdown table.
"""

import streamlit as st
import pandas as pd
from dashboard.data_loader import load_all_monthly_data, get_monthly_summary


def render_overview():
    st.markdown("## Data Overview")
    st.markdown("---")

    # Load monthly summary (lightweight — only reads headers + mapstatsid/date columns)
    summary_df = get_monthly_summary()

    if summary_df.empty:
        st.warning("No data files found. Check your config.py paths.")
        return

    # ── Metric cards ──
    total_rows = summary_df["Rows"].sum()
    total_matches = summary_df["Matches"].sum()
    total_files = len(summary_df)
    date_range = f"{summary_df['From'].min()} to {summary_df['To'].max()}"

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Matches", f"{total_matches:,}")
    c2.metric("Total Player Rows", f"{total_rows:,}")
    c3.metric("Monthly Files", total_files)
    c4.metric("Date Range", date_range)

    st.markdown("---")

    # ── Matches per month bar chart ──
    st.markdown("### Matches Per Month")

    chart_data = summary_df[["Month", "Matches"]].copy()
    chart_data = chart_data.set_index("Month")
    st.bar_chart(chart_data, color="#ff6b00")

    st.markdown("---")

    # ── Monthly file breakdown table ──
    st.markdown("### Monthly File Breakdown")

    # Style the dataframe
    styled = summary_df.copy()
    st.dataframe(
        styled,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Month": st.column_config.TextColumn("Month", width="small"),
            "Type": st.column_config.TextColumn("Type", width="small"),
            "Rows": st.column_config.NumberColumn("Rows", format="%d"),
            "Matches": st.column_config.NumberColumn("Matches", format="%d"),
            "From": st.column_config.TextColumn("From"),
            "To": st.column_config.TextColumn("To"),
            "Size (MB)": st.column_config.NumberColumn("Size (MB)", format="%.2f"),
        },
    )

    # ── Quick stats ──
    st.markdown("---")
    st.markdown("### Quick Stats")

    data = load_all_monthly_data()
    if data.empty:
        return

    col1, col2, col3 = st.columns(3)

    if "team_name" in data.columns:
        unique_teams = data["team_name"].nunique()
        col1.metric("Unique Teams", f"{unique_teams:,}")

    if "player_name" in data.columns:
        unique_players = data["player_name"].nunique()
        col2.metric("Unique Players", f"{unique_players:,}")

    if "event" in data.columns:
        unique_events = data["event"].nunique()
        col3.metric("Unique Events", f"{unique_events:,}")
