"""
Parse Aug 24, 2025 match JSONs and append to existing CS_data_dump_2025-081.csv
Uses the same parsing logic as 2_json_to_csv/json_to_csv.ipynb
"""

import json, os, re
from bs4 import BeautifulSoup, SoupStrainer
import pandas as pd
from datetime import datetime

# ── Paths ──
SCRAPED_DIR = r"C:\Users\Stoner2\Desktop\memories\All CS DATA\All_Games_Json\20250824"
EXISTING_CSV = r"C:\Users\Stoner2\Desktop\My Carear Is more important I guess\memories\All CS DATA\All_Games_Json\CS_data_dump_2025-08.csv"
OUTPUT_CSV = EXISTING_CSV  # append in-place

USE_STRAINER = True

# ── Helpers (copied from notebook) ──
def get_html_content(data):
    try:
        return data["solution"]["response"]
    except (KeyError, TypeError):
        return ""

def bs(html):
    if USE_STRAINER:
        only = SoupStrainer(["div", "span", "table", "thead", "tbody", "tr", "td", "th"])
        return BeautifulSoup(html, "html.parser", parse_only=only)
    return BeautifulSoup(html, "html.parser")

def text_no_parens(s: str) -> str:
    s = s.strip()
    if "(" in s:
        return re.split(r"\s*\(", s, maxsplit=1)[0].strip()
    return s

def get_map_name(soup):
    map_name = "Unknown"
    try:
        map_name_element = soup.find("span", class_="bold", string="Map")
        if map_name_element:
            parent = map_name_element.find_parent()
            if parent and parent.next_sibling:
                map_name = str(parent.next_sibling).strip()
    except Exception:
        pass
    return map_name

def get_starting_side(soup):
    try:
        match_info_row = soup.find("div", class_="match-info-row")
        right = match_info_row.find("div", class_="right") if match_info_row else None
        if right:
            for sp in right.find_all("span"):
                classes = sp.get("class", []) or []
                if "ct-color" in classes:
                    return "CT"
                if "t-color" in classes:
                    return "T"
    except Exception:
        pass
    return "Unknown"

def get_firstkills_clutches(soup):
    fk = ["0", "0"]
    cl = ["0", "0"]
    try:
        fk_div = soup.find("div", class_="bold", string="First kills")
        if fk_div:
            right = fk_div.find_previous_sibling("div", class_="right")
            if right:
                fk = [p.strip() for p in right.get_text(strip=True).split(" : ")]
    except Exception:
        pass
    try:
        cl_div = soup.find("div", class_="bold", string="Clutches won")
        if cl_div:
            right = cl_div.find_previous_sibling("div", class_="right")
            if right:
                cl = [p.strip() for p in right.get_text(strip=True).split(" : ")]
    except Exception:
        pass
    return fk, cl

def get_teams(soup, first_kills, clutches_won):
    left = {"team_name": "Unknown", "team_id": "Unknown", "score": "0", "status": "lost",
            "first_kills": first_kills[0], "clutches_won": clutches_won[0]}
    right = {"team_name": "Unknown", "team_id": "Unknown", "score": "0", "status": "lost",
             "first_kills": first_kills[1], "clutches_won": clutches_won[1]}
    try:
        left_div = soup.find("div", class_="team-left")
        a = left_div.find("a") if left_div else None
        if a:
            left["team_name"] = a.get_text(strip=True)
            try:
                left["team_id"] = a["href"].rstrip("/").split("/")[-2]
            except Exception:
                pass
        bold = left_div.find("div", class_="bold") if left_div else None
        if bold:
            left["score"] = bold.get_text(strip=True)
            cls = bold.get("class", []) or []
            left["status"] = "won" if any("won" in c for c in cls) else "lost"
    except Exception:
        pass
    try:
        right_div = soup.find("div", class_="team-right")
        a = right_div.find("a") if right_div else None
        if a:
            right["team_name"] = a.get_text(strip=True)
            try:
                right["team_id"] = a["href"].rstrip("/").split("/")[-2]
            except Exception:
                pass
        bold = right_div.find("div", class_="bold") if right_div else None
        if bold:
            right["score"] = bold.get_text(strip=True)
            cls = bold.get("class", []) or []
            right["status"] = "won" if any("won" in c for c in cls) else "lost"
    except Exception:
        pass
    return left, right

def get_match_format(soup):
    try:
        breakdown = soup.find("div", class_="bold", string="Breakdown")
        right = breakdown.find_previous_sibling("div", class_="right") if breakdown else None
        if right:
            txt = right.get_text(strip=True)
            if "(" in txt and ")" in txt:
                first_block = txt.split(")")[0].split("(")[-1]
                a, b = [int(x) for x in first_block.split(":")]
                total = a + b
                if total == 15:
                    return "MR16"
                if total == 12:
                    return "MR13"
    except Exception:
        pass
    return "Unknown"

def get_event_name(soup):
    try:
        div = soup.find("div", class_="stats-match-menu")
        header = div.find("div", class_="menu-header") if div else None
        if header:
            return header.get_text(strip=True)
    except Exception:
        pass
    return "Unknown"

def both_tab_is_active(soup) -> bool:
    both_div = soup.find("div", class_="all-stats", string=lambda s: s and s.strip() == "Both")
    return bool(both_div and "active" in (both_div.get("class") or []))

def get_both_team_tables(soup):
    filtered = []
    both_div = soup.find("div", class_="all-stats", string=lambda s: s and s.strip() == "Both")
    if both_div and "active" in (both_div.get("class") or []):
        node = both_div
        tables_after = []
        while True:
            node = node.find_next(["div", "table"])
            if not node:
                break
            if node.name == "div" and "all-stats" in (node.get("class") or []) and node is not both_div:
                break
            if node.name == "table":
                cls = node.get("class") or []
                if "stats-table" in cls and "totalstats" in cls and "totalstats-hidden" not in cls:
                    tables_after.append(node)
        seen = set()
        for t in tables_after:
            th = t.find("th", class_="st-teamname")
            name = th.get_text(strip=True) if th else None
            if name and name not in seen:
                filtered.append(t)
                seen.add(name)
            if len(filtered) == 2:
                break
        if filtered:
            return filtered
    candidates = []
    for t in soup.select("table.stats-table.totalstats"):
        cls = t.get("class") or []
        if "totalstats-hidden" not in cls:
            candidates.append(t)
    seen = set()
    for t in candidates:
        th = t.find("th", class_="st-teamname")
        name = th.get_text(strip=True) if th else None
        if name and name not in seen:
            filtered.append(t)
            seen.add(name)
        if len(filtered) == 2:
            break
    return filtered

def parse_player_rows(team_table):
    tbody = team_table.find("tbody")
    if not tbody:
        return
    for row in tbody.find_all("tr"):
        td_player = row.find("td", class_="st-player")
        if not td_player:
            continue
        a = td_player.find("a")
        if not a:
            continue
        player_name = a.get_text(strip=True)
        href = a.get("href", "")
        player_id = href.rstrip("/").split("/")[-2] if "/" in href else "Unknown"

        td_k = row.find("td", class_="st-kills")
        kills = "0"; headshots = "0"
        if td_k:
            k_txt = td_k.get_text(strip=True)
            kills = text_no_parens(k_txt)
            m = re.search(r"\((\d+)\)", k_txt)
            if m:
                headshots = m.group(1)

        td_a = row.find("td", class_="st-assists")
        assists = "0"; flash_assists = "0"
        if td_a:
            a_txt = td_a.get_text(strip=True)
            assists = text_no_parens(a_txt)
            m = re.search(r"\((\d+)\)", a_txt)
            if m:
                flash_assists = m.group(1)

        td_d = row.find("td", class_="st-deaths")
        deaths = "0"
        if td_d:
            deaths = text_no_parens(td_d.get_text(strip=True))

        td_adr = row.find("td", class_="st-adr")
        adr = td_adr.get_text(strip=True) if td_adr else "0"

        td_rat = row.find("td", class_="st-rating")
        rating = td_rat.get_text(strip=True) if td_rat else "0"

        yield {
            "player_name": player_name,
            "player_id": player_id,
            "kills": kills,
            "headshots": headshots,
            "assists": assists,
            "flash_assists": flash_assists,
            "deaths": deaths,
            "adr": adr,
            "rating": rating
        }

# ── Main ──
date_obj = datetime(2025, 8, 24)
all_rows = []
dedup = set()
skipped = 0
errors = 0

print(f"Processing {SCRAPED_DIR} ...")
for json_file in sorted(os.listdir(SCRAPED_DIR)):
    if not json_file.lower().endswith(".json"):
        continue

    file_path = os.path.join(SCRAPED_DIR, json_file)
    mapstatsid = os.path.splitext(json_file)[0]
    print(f"  Parsing game ID: {mapstatsid}", end="")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f" -- ERROR reading JSON: {e}")
        errors += 1
        continue

    html = get_html_content(data)
    if not html:
        print(" -- No HTML content, skipping")
        skipped += 1
        continue

    soup = bs(html)

    if not both_tab_is_active(soup):
        pass  # fallback in get_both_team_tables handles this

    map_name = get_map_name(soup)
    team_left_start = get_starting_side(soup)
    (fk_l, fk_r), (cl_l, cl_r) = get_firstkills_clutches(soup)
    team_left, team_right = get_teams(soup, (fk_l, fk_r), (cl_l, cl_r))
    match_format = get_match_format(soup)
    event_name = get_event_name(soup)

    team_tables = get_both_team_tables(soup)
    if not team_tables:
        print(" -- No stats tables found, skipping")
        skipped += 1
        continue

    match_rows = 0
    for team_table in team_tables:
        th_name = team_table.find("th", class_="st-teamname")
        header_team_name = th_name.get_text(strip=True) if th_name else None

        if header_team_name == team_left["team_name"]:
            team = team_left
            start_side = team_left_start
        elif header_team_name == team_right["team_name"]:
            team = team_right
            start_side = ("T" if team_left_start == "CT" else "CT" if team_left_start in ("CT", "T") else "Unknown")
        else:
            team = {"team_name": header_team_name or "Unknown", "team_id": "Unknown",
                    "score": "0", "status": "lost",
                    "first_kills": "0", "clutches_won": "0"}
            start_side = "Unknown"

        for stat in parse_player_rows(team_table):
            key = (mapstatsid, team.get("team_name", "Unknown"), stat["player_id"])
            if key in dedup:
                continue
            dedup.add(key)

            all_rows.append({
                **stat,
                "mapstatsid": mapstatsid,
                "date": date_obj,
                "event": event_name,
                "match_format": match_format,
                "team_name": team.get("team_name", "Unknown"),
                "team_id": team.get("team_id", "Unknown"),
                "team_score": team.get("score", "0"),
                "team_status": team.get("status", "lost"),
                "team_first_kills": team.get("first_kills", "0"),
                "team_clutches_won": team.get("clutches_won", "0"),
                "map_name": map_name,
                "start": start_side
            })
            match_rows += 1

    print(f" -- {match_rows} player rows")

print(f"\n{'='*60}")
print(f"Parsed {len(all_rows)} total player rows from {len(os.listdir(SCRAPED_DIR))} files")
print(f"Skipped: {skipped}, Errors: {errors}")

if not all_rows:
    print("No data to append!")
    exit(1)

# Create new day DataFrame
new_df = pd.DataFrame(all_rows)
print(f"\nNew data shape: {new_df.shape}")
print(f"Sample:\n{new_df.head(3).to_string()}")

# Load existing CSV and append
print(f"\nLoading existing CSV: {EXISTING_CSV}")
existing_df = pd.read_csv(EXISTING_CSV)
print(f"Existing data shape: {existing_df.shape}")

# Check for duplicate mapstatsids (in case we accidentally re-run)
existing_ids = set(existing_df["mapstatsid"].astype(str).unique())
new_ids = set(new_df["mapstatsid"].astype(str).unique())
overlap = existing_ids & new_ids
if overlap:
    print(f"WARNING: {len(overlap)} mapstatsids already exist in CSV. Removing dupes from new data.")
    new_df = new_df[~new_df["mapstatsid"].astype(str).isin(overlap)]

if new_df.empty:
    print("All new data was already in the CSV. Nothing to append.")
    exit(0)

# Union
combined_df = pd.concat([existing_df, new_df], ignore_index=True)
print(f"Combined data shape: {combined_df.shape}")

# Save
combined_df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
print(f"\nSaved to {OUTPUT_CSV}")
print("Done!")
