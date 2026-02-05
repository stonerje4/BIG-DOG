"""
Auto-Fix tab: scrape missing matches and parse them into CSV.
"""

import streamlit as st
from datetime import date
from dashboard.gap_detector import detect_gaps
from dashboard.scraper_bridge import (
    fetch_match_list,
    scrape_single_match,
    parse_and_append,
)


def render_autofix(node_available: bool = False, flaresolverr_available: bool = False):
    st.markdown("## Auto-Fix")
    st.markdown("Detect and fix missing match data for a selected date.")
    st.markdown("---")

    # ── Date picker (synced with inspector if available) ──
    default_date = date(2025, 8, 23)
    if "inspector_date_str" in st.session_state:
        try:
            parts = st.session_state["inspector_date_str"].split("-")
            default_date = date(int(parts[0]), int(parts[1]), int(parts[2]))
        except Exception:
            pass

    selected = st.date_input(
        "Select date to fix",
        value=default_date,
        min_value=date(2023, 8, 1),
        max_value=date.today(),
        key="autofix_date",
    )
    date_str = selected.strftime("%Y-%m-%d")

    # ── Run gap detection ──
    report = detect_gaps(date_str)

    # ── Status summary ──
    st.markdown("### Gap Summary")

    if not report.match_list_exists:
        st.markdown(
            f'<div style="background:#16213e; border:1px solid #ff6b0040; '
            f'border-radius:8px; padding:20px; text-align:center;">'
            f'<p style="color:#ff4444; font-size:1.2rem; margin:0;">NO MATCH LIST</p>'
            f'<p style="color:#8892a0; margin:5px 0 0 0;">'
            f'No matchDetails-{date_str}.json found</p></div>',
            unsafe_allow_html=True,
        )
        st.markdown("")

        # Fetch match list button
        if node_available:
            if st.button("Fetch Match List from HLTV", key="fetch_list"):
                with st.spinner("Fetching match list from HLTV..."):
                    ok, msg = fetch_match_list(date_str)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
        else:
            st.warning(
                "Node.js not available. Run the scraper manually:\n\n"
                "```\ncd CSBot/1_scraping\n"
                "# Update dates in scrape_matches.test.ts\n"
                "npx jest --runInBand\n```"
            )
        return

    # Show gap counts
    expected = len(report.expected)
    scraped = len(report.scraped_ids & set(report.expected.keys()))
    parsed = len(report.parsed_ids & set(report.expected.keys()))
    missing_scrape = len(report.missing_scrape)
    missing_parse = len(report.missing_parse)

    c1, c2, c3 = st.columns(3)
    c1.metric("Expected", expected)
    c2.metric("Missing Scrape", missing_scrape)
    c3.metric("Missing Parse", missing_parse)

    if missing_scrape == 0 and missing_parse == 0:
        st.success(f"**ALL GOOD** — {expected} matches fully scraped and parsed.")
        return

    st.markdown("---")

    # ── List what's missing ──
    if report.missing_scrape:
        st.markdown("#### Missing Scrapes")
        for msid in sorted(report.missing_scrape, key=int):
            desc = report.expected.get(msid, "unknown")
            st.markdown(
                f'<span style="color:#ff4444;">&#9679;</span> '
                f'`{msid}` — {desc}',
                unsafe_allow_html=True,
            )

    if report.missing_parse:
        st.markdown("#### Missing Parses")
        for msid in sorted(report.missing_parse, key=int):
            desc = report.expected.get(msid, "unknown")
            st.markdown(
                f'<span style="color:#ffa500;">&#9679;</span> '
                f'`{msid}` — {desc}',
                unsafe_allow_html=True,
            )

    st.markdown("---")

    # ── Action buttons ──
    st.markdown("### Fix Missing Data")

    col_a, col_b = st.columns(2)

    # Scrape missing button
    with col_a:
        scrape_disabled = not flaresolverr_available or missing_scrape == 0
        if scrape_disabled and not flaresolverr_available and missing_scrape > 0:
            st.warning("FlareSolverr not running (localhost:8191)")

        if st.button(
            f"Scrape {missing_scrape} Missing Matches",
            disabled=scrape_disabled,
            key="btn_scrape",
        ):
            progress = st.progress(0)
            log = st.empty()
            errors = []

            for i, msid in enumerate(sorted(report.missing_scrape, key=int)):
                desc = report.expected.get(msid, "unknown")
                log.text(f"Scraping {msid} ({desc})...")
                ok, msg = scrape_single_match(msid, desc, date_str)
                if not ok:
                    errors.append(msg)
                    log.text(f"FAILED: {msg}")
                progress.progress((i + 1) / missing_scrape)

            if errors:
                st.error(f"{len(errors)} scrape(s) failed. Check FlareSolverr.")
                for e in errors:
                    st.text(f"  {e}")
            else:
                st.success(f"Scraped {missing_scrape} matches successfully!")

    # Parse missing button
    with col_b:
        total_to_parse = missing_parse + missing_scrape  # newly scraped also need parsing
        if st.button(
            f"Parse All Unparsed ({total_to_parse})",
            disabled=total_to_parse == 0,
            key="btn_parse",
        ):
            # Combine both sets: scraped-but-not-parsed + freshly-scraped
            to_parse = report.missing_parse | report.missing_scrape
            progress = st.progress(0)
            log = st.empty()
            total_rows_added = 0
            errors = []

            for i, msid in enumerate(sorted(to_parse, key=int)):
                log.text(f"Parsing {msid}...")
                rows, msg = parse_and_append(msid, date_str)
                total_rows_added += rows
                if rows == 0 and "not found" in msg.lower():
                    errors.append(msg)
                progress.progress((i + 1) / len(to_parse))

            log.empty()
            if errors:
                st.warning(f"{len(errors)} match(es) couldn't be parsed (JSON missing?).")
                for e in errors:
                    st.text(f"  {e}")
            st.success(f"Added {total_rows_added} player rows to CSV.")

    st.markdown("---")
    if st.button("Re-check Gaps", key="btn_recheck"):
        st.rerun()
