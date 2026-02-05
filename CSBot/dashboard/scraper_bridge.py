"""
Bridge to scraping infrastructure: FlareSolverr (Python) and Node.js HLTV package.
"""

import json, os, subprocess, time, random
import requests
import pandas as pd

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from parsing.core import parse_one_json


# ── Service checks ──

def check_node_available() -> bool:
    """Check if Node.js is on PATH."""
    try:
        result = subprocess.run(
            ["node", "--version"],
            capture_output=True, text=True, timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def check_hltv_package() -> bool:
    """Check if the hltv npm package is installed in 1_scraping/."""
    scraper_dir = os.path.join(config.PROJECT_ROOT, "1_scraping")
    return os.path.isdir(os.path.join(scraper_dir, "node_modules", "hltv"))


def check_flaresolverr() -> bool:
    """Check if FlareSolverr is reachable."""
    try:
        resp = requests.get("http://localhost:8191/", timeout=5)
        return resp.status_code == 200
    except Exception:
        return False


# ── Match list fetching (Node.js) ──

def fetch_match_list(date_str: str) -> tuple:
    """
    Call Node.js to fetch the HLTV match list for a date.
    Returns (success: bool, message: str).
    """
    scraper_dir = os.path.join(config.PROJECT_ROOT, "1_scraping")
    out_dir = config.RAW_MATCH_LISTS
    out_file = os.path.join(out_dir, f"matchDetails-{date_str}.json")

    if os.path.exists(out_file):
        return True, f"Match list already exists for {date_str}"

    os.makedirs(out_dir, exist_ok=True)

    # Inline Node.js script that uses the hltv package
    js_code = f"""
const HLTV = require('hltv').default;
const fs = require('fs');
const path = require('path');

const date = '{date_str}';
const outFile = {json.dumps(out_file).replace(chr(92), chr(92)+chr(92))};

(async () => {{
    try {{
        const stats = await HLTV.getMatchesStats({{
            startDate: date,
            endDate: date,
            delayBetweenPageRequests: 5500
        }});
        const details = stats.map(m => ({{
            mapStatsId: m.mapStatsId,
            match: (m.team1.name + '-vs-' + m.team2.name)
                .toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''),
            date: date
        }}));
        fs.writeFileSync(outFile, JSON.stringify(details, null, 2));
        console.log('OK:' + details.length);
    }} catch (e) {{
        console.error('ERROR:' + e.message);
        process.exit(1);
    }}
}})();
"""

    try:
        result = subprocess.run(
            ["node", "-e", js_code],
            cwd=scraper_dir,
            capture_output=True, text=True,
            timeout=120,
        )
        if result.returncode == 0:
            stdout = result.stdout.strip()
            count = stdout.split("OK:")[-1] if "OK:" in stdout else "?"
            return True, f"Fetched {count} matches for {date_str}"
        else:
            return False, f"Node error: {result.stderr.strip()}"
    except subprocess.TimeoutExpired:
        return False, "Timed out waiting for HLTV response"
    except FileNotFoundError:
        return False, "Node.js not found on PATH"


# ── Individual match scraping (FlareSolverr) ──

def scrape_single_match(map_stats_id: str, match_descriptor: str, date_str: str) -> tuple:
    """
    POST to FlareSolverr to fetch a single match page.
    Returns (success: bool, message: str).
    """
    date_folder = date_str.replace("-", "")
    out_dir = os.path.join(config.RAW_MATCH_JSON, date_folder)
    os.makedirs(out_dir, exist_ok=True)

    out_file = os.path.join(out_dir, f"{map_stats_id}.json")
    if os.path.exists(out_file):
        return True, f"{map_stats_id} already scraped"

    url = f"https://www.hltv.org/stats/matches/mapstatsid/{map_stats_id}/{match_descriptor}"

    try:
        resp = requests.post(
            config.FLARESOLVERR_URL,
            json={"cmd": "request.get", "url": url, "maxTimeout": 60000},
            timeout=90,
        )
        resp.raise_for_status()
        data = resp.json()

        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        # Rate limiting (matches the 2.5-3.2s pattern from the TS scraper)
        time.sleep(random.uniform(2.5, 3.2))
        return True, f"Scraped {map_stats_id}"
    except requests.Timeout:
        return False, f"Timeout scraping {map_stats_id}"
    except Exception as e:
        return False, f"Error scraping {map_stats_id}: {e}"


# ── Parse and append to CSV ──

def parse_and_append(map_stats_id: str, date_str: str) -> tuple:
    """
    Parse a single match JSON and append rows to the monthly CSV.
    Returns (rows_added: int, message: str).
    """
    date_folder = date_str.replace("-", "")
    json_path = os.path.join(config.RAW_MATCH_JSON, date_folder, f"{map_stats_id}.json")

    # Also check the alternate location
    if not os.path.exists(json_path):
        alt_path = os.path.join(config.GAMES_ALREADY_DIR, date_folder, f"{map_stats_id}.json")
        if os.path.exists(alt_path):
            json_path = alt_path
        else:
            return 0, f"JSON not found for {map_stats_id}"

    rows = parse_one_json(json_path, date_str)
    if not rows:
        return 0, f"No player rows parsed from {map_stats_id}"

    month_str = date_str[:7]
    csv_path = os.path.join(config.RAW_MATCH_JSON, f"CS_data_dump_{month_str}.csv")

    new_df = pd.DataFrame(rows)

    if os.path.exists(csv_path):
        existing_df = pd.read_csv(csv_path)
        existing_ids = set(existing_df["mapstatsid"].astype(str).unique())
        if map_stats_id in existing_ids:
            return 0, f"{map_stats_id} already in CSV"
        combined = pd.concat([existing_df, new_df], ignore_index=True)
    else:
        combined = new_df

    combined.to_csv(csv_path, index=False, encoding="utf-8-sig")
    return len(rows), f"Parsed {map_stats_id}: {len(rows)} player rows added"
