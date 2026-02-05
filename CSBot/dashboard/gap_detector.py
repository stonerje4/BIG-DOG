"""
Gap detection: compare match lists vs scraped JSONs vs parsed CSV entries.
"""

import os
from dataclasses import dataclass, field
from dashboard.data_loader import (
    get_match_list_for_date,
    count_scraped_jsons,
    get_parsed_ids_for_month,
)


@dataclass
class GapReport:
    match_list_exists: bool = False
    expected: dict = field(default_factory=dict)      # mapStatsId -> match descriptor
    scraped_ids: set = field(default_factory=set)
    parsed_ids: set = field(default_factory=set)
    missing_scrape: set = field(default_factory=set)   # need to fetch from HLTV
    missing_parse: set = field(default_factory=set)    # scraped but not in CSV
    details: list = field(default_factory=list)        # per-match breakdown


def detect_gaps(date_str: str) -> GapReport:
    """
    Detect missing matches for a given date.

    Args:
        date_str: Date in YYYY-MM-DD format

    Returns:
        GapReport with all gap information
    """
    report = GapReport()

    # Step 1: Load match list
    match_list = get_match_list_for_date(date_str)
    if match_list is None:
        return report

    report.match_list_exists = True
    report.expected = {
        str(m["mapStatsId"]): m.get("match", "unknown")
        for m in match_list
    }

    # Step 2: Check scraped JSONs
    _, report.scraped_ids = count_scraped_jsons(date_str)

    # Step 3: Check parsed CSV
    month_str = date_str[:7]  # "2025-08"
    report.parsed_ids = get_parsed_ids_for_month(month_str)

    # Step 4: Compute gaps
    expected_set = set(report.expected.keys())
    report.missing_scrape = expected_set - report.scraped_ids
    report.missing_parse = (report.scraped_ids & expected_set) - report.parsed_ids

    # Build per-match detail
    for msid in sorted(report.expected.keys(), key=int):
        report.details.append({
            "mapStatsId": msid,
            "Match": report.expected[msid],
            "Scraped": msid in report.scraped_ids,
            "Parsed": msid in report.parsed_ids,
        })

    return report
