"""
Data access layer for the CS2 dashboard.
Reads CSVs/XLSX, match lists, counts scraped JSONs.
"""

import json, os, re
import pandas as pd
import streamlit as st

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


# Regex for standard monthly dump filenames
_MONTHLY_RE = re.compile(r"^CS_data_dump_(\d{4}-\d{2})\.(csv|xlsx)$")


@st.cache_data(ttl=300)
def load_all_monthly_data() -> pd.DataFrame:
    """Load and concatenate all CS_data_dump_YYYY-MM.{csv,xlsx} files."""
    all_dfs = []
    data_dir = config.RAW_MATCH_JSON

    if not os.path.isdir(data_dir):
        return pd.DataFrame()

    for f in sorted(os.listdir(data_dir)):
        m = _MONTHLY_RE.match(f)
        if not m:
            continue
        path = os.path.join(data_dir, f)
        ext = m.group(2)
        try:
            if ext == "csv":
                df = pd.read_csv(path)
            else:
                df = pd.read_excel(path)
            df["_source_file"] = f
            df["_month"] = m.group(1)
            all_dfs.append(df)
        except Exception:
            continue

    if not all_dfs:
        return pd.DataFrame()
    return pd.concat(all_dfs, ignore_index=True)


def get_monthly_summary() -> pd.DataFrame:
    """One row per monthly file: month, type, rows, unique matches, date range, file size."""
    data_dir = config.RAW_MATCH_JSON
    rows = []

    if not os.path.isdir(data_dir):
        return pd.DataFrame()

    for f in sorted(os.listdir(data_dir)):
        m = _MONTHLY_RE.match(f)
        if not m:
            continue
        path = os.path.join(data_dir, f)
        month = m.group(1)
        ext = m.group(2).upper()
        size_mb = os.path.getsize(path) / (1024 * 1024)

        try:
            if ext == "CSV":
                df = pd.read_csv(path, usecols=["mapstatsid", "date"])
            else:
                df = pd.read_excel(path, usecols=["mapstatsid", "date"])

            row_count = len(df)
            unique_matches = df["mapstatsid"].nunique()
            dates = pd.to_datetime(df["date"], errors="coerce").dropna()
            date_min = dates.min().strftime("%Y-%m-%d") if len(dates) > 0 else "?"
            date_max = dates.max().strftime("%Y-%m-%d") if len(dates) > 0 else "?"
        except Exception:
            row_count = 0
            unique_matches = 0
            date_min = "?"
            date_max = "?"

        rows.append({
            "Month": month,
            "Type": ext,
            "Rows": row_count,
            "Matches": unique_matches,
            "From": date_min,
            "To": date_max,
            "Size (MB)": round(size_mb, 2),
        })

    return pd.DataFrame(rows)


def get_match_list_for_date(date_str: str):
    """Load matchDetails-{date_str}.json. Returns list of dicts or None."""
    path = os.path.join(config.RAW_MATCH_LISTS, f"matchDetails-{date_str}.json")
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def count_scraped_jsons(date_str: str) -> tuple:
    """Count scraped match JSONs for a date. Returns (count, set_of_ids)."""
    date_folder = date_str.replace("-", "")
    ids = set()

    for base in [config.RAW_MATCH_JSON, config.GAMES_ALREADY_DIR]:
        folder = os.path.join(base, date_folder)
        if os.path.isdir(folder):
            for f in os.listdir(folder):
                if f.endswith(".json"):
                    ids.add(os.path.splitext(f)[0])

    return len(ids), ids


def get_parsed_ids_for_month(month_str: str) -> set:
    """Return set of mapstatsid strings from the monthly CSV/XLSX."""
    csv_path = os.path.join(config.RAW_MATCH_JSON, f"CS_data_dump_{month_str}.csv")
    xlsx_path = os.path.join(config.RAW_MATCH_JSON, f"CS_data_dump_{month_str}.xlsx")

    try:
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path, usecols=["mapstatsid"])
        elif os.path.exists(xlsx_path):
            df = pd.read_excel(xlsx_path, usecols=["mapstatsid"])
        else:
            return set()
        return set(df["mapstatsid"].astype(str).unique())
    except Exception:
        return set()


def list_available_match_list_dates() -> list:
    """Return sorted list of dates that have matchDetails JSON files."""
    match_dir = config.RAW_MATCH_LISTS
    dates = []
    if not os.path.isdir(match_dir):
        return dates
    for f in sorted(os.listdir(match_dir)):
        m = re.match(r"^matchDetails-(\d{4}-\d{2}-\d{2})\.json$", f)
        if m:
            dates.append(m.group(1))
    return dates


def list_scraped_date_folders() -> list:
    """Return sorted list of YYYYMMDD folders that have scraped JSONs."""
    folders = set()
    for base in [config.RAW_MATCH_JSON, config.GAMES_ALREADY_DIR]:
        if not os.path.isdir(base):
            continue
        for d in os.listdir(base):
            if re.match(r"^\d{8}$", d) and os.path.isdir(os.path.join(base, d)):
                folders.add(d)
    return sorted(folders)
