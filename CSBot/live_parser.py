"""
Live parser: watches for new match JSONs and parses them into the CSV as they arrive.
Run this ALONGSIDE the scraper so parsing happens in real-time.
"""

import json, os, re, time, sys
from bs4 import BeautifulSoup, SoupStrainer
import pandas as pd
from datetime import datetime

# ── Config ──
WATCH_BASE = r"C:\Users\Stoner2\Desktop\memories\All CS DATA\All_Games_Json"
OUTPUT_CSV = r"C:\Users\Stoner2\Desktop\My Carear Is more important I guess\memories\All CS DATA\All_Games_Json\CS_data_dump_2025-08.csv"
DATE_FOLDERS = ["20250823"]
POLL_INTERVAL = 3  # seconds between checks
IDLE_TIMEOUT = 120  # stop after 2 min of no new files

USE_STRAINER = True

# ── Track what we've already parsed ──
parsed_files = set()

# ── Helpers (same as notebook) ──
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
        el = soup.find("span", class_="bold", string="Map")
        if el:
            parent = el.find_parent()
            if parent and parent.next_sibling:
                map_name = str(parent.next_sibling).strip()
    except Exception:
        pass
    return map_name

def get_starting_side(soup):
    try:
        row = soup.find("div", class_="match-info-row")
        right = row.find("div", class_="right") if row else None
        if right:
            for sp in right.find_all("span"):
                cls = sp.get("class", []) or []
                if "ct-color" in cls: return "CT"
                if "t-color" in cls: return "T"
    except Exception:
        pass
    return "Unknown"

def get_firstkills_clutches(soup):
    fk = ["0", "0"]; cl = ["0", "0"]
    try:
        fk_div = soup.find("div", class_="bold", string="First kills")
        if fk_div:
            right = fk_div.find_previous_sibling("div", class_="right")
            if right: fk = [p.strip() for p in right.get_text(strip=True).split(" : ")]
    except Exception: pass
    try:
        cl_div = soup.find("div", class_="bold", string="Clutches won")
        if cl_div:
            right = cl_div.find_previous_sibling("div", class_="right")
            if right: cl = [p.strip() for p in right.get_text(strip=True).split(" : ")]
    except Exception: pass
    return fk, cl

def get_teams(soup, first_kills, clutches_won):
    left = {"team_name": "Unknown", "team_id": "Unknown", "score": "0", "status": "lost",
            "first_kills": first_kills[0], "clutches_won": clutches_won[0]}
    right = {"team_name": "Unknown", "team_id": "Unknown", "score": "0", "status": "lost",
             "first_kills": first_kills[1], "clutches_won": clutches_won[1]}
    try:
        ld = soup.find("div", class_="team-left")
        a = ld.find("a") if ld else None
        if a:
            left["team_name"] = a.get_text(strip=True)
            try: left["team_id"] = a["href"].rstrip("/").split("/")[-2]
            except: pass
        bold = ld.find("div", class_="bold") if ld else None
        if bold:
            left["score"] = bold.get_text(strip=True)
            cls = bold.get("class", []) or []
            left["status"] = "won" if any("won" in c for c in cls) else "lost"
    except Exception: pass
    try:
        rd = soup.find("div", class_="team-right")
        a = rd.find("a") if rd else None
        if a:
            right["team_name"] = a.get_text(strip=True)
            try: right["team_id"] = a["href"].rstrip("/").split("/")[-2]
            except: pass
        bold = rd.find("div", class_="bold") if rd else None
        if bold:
            right["score"] = bold.get_text(strip=True)
            cls = bold.get("class", []) or []
            right["status"] = "won" if any("won" in c for c in cls) else "lost"
    except Exception: pass
    return left, right

def get_match_format(soup):
    try:
        bd = soup.find("div", class_="bold", string="Breakdown")
        right = bd.find_previous_sibling("div", class_="right") if bd else None
        if right:
            txt = right.get_text(strip=True)
            if "(" in txt and ")" in txt:
                block = txt.split(")")[0].split("(")[-1]
                a, b = [int(x) for x in block.split(":")]
                total = a + b
                if total == 15: return "MR16"
                if total == 12: return "MR13"
    except Exception: pass
    return "Unknown"

def get_event_name(soup):
    try:
        div = soup.find("div", class_="stats-match-menu")
        header = div.find("div", class_="menu-header") if div else None
        if header: return header.get_text(strip=True)
    except Exception: pass
    return "Unknown"

def get_both_team_tables(soup):
    filtered = []
    both_div = soup.find("div", class_="all-stats", string=lambda s: s and s.strip() == "Both")
    if both_div and "active" in (both_div.get("class") or []):
        node = both_div; tables_after = []
        while True:
            node = node.find_next(["div", "table"])
            if not node: break
            if node.name == "div" and "all-stats" in (node.get("class") or []) and node is not both_div: break
            if node.name == "table":
                cls = node.get("class") or []
                if "stats-table" in cls and "totalstats" in cls and "totalstats-hidden" not in cls:
                    tables_after.append(node)
        seen = set()
        for t in tables_after:
            th = t.find("th", class_="st-teamname")
            name = th.get_text(strip=True) if th else None
            if name and name not in seen: filtered.append(t); seen.add(name)
            if len(filtered) == 2: break
        if filtered: return filtered
    candidates = []
    for t in soup.select("table.stats-table.totalstats"):
        cls = t.get("class") or []
        if "totalstats-hidden" not in cls: candidates.append(t)
    seen = set()
    for t in candidates:
        th = t.find("th", class_="st-teamname")
        name = th.get_text(strip=True) if th else None
        if name and name not in seen: filtered.append(t); seen.add(name)
        if len(filtered) == 2: break
    return filtered

def parse_player_rows(team_table):
    tbody = team_table.find("tbody")
    if not tbody: return
    for row in tbody.find_all("tr"):
        td_player = row.find("td", class_="st-player")
        if not td_player: continue
        a = td_player.find("a")
        if not a: continue
        player_name = a.get_text(strip=True)
        href = a.get("href", "")
        player_id = href.rstrip("/").split("/")[-2] if "/" in href else "Unknown"
        td_k = row.find("td", class_="st-kills"); kills = "0"; headshots = "0"
        if td_k:
            k_txt = td_k.get_text(strip=True); kills = text_no_parens(k_txt)
            m = re.search(r"\((\d+)\)", k_txt)
            if m: headshots = m.group(1)
        td_a = row.find("td", class_="st-assists"); assists = "0"; flash_assists = "0"
        if td_a:
            a_txt = td_a.get_text(strip=True); assists = text_no_parens(a_txt)
            m = re.search(r"\((\d+)\)", a_txt)
            if m: flash_assists = m.group(1)
        td_d = row.find("td", class_="st-deaths"); deaths = "0"
        if td_d: deaths = text_no_parens(td_d.get_text(strip=True))
        td_adr = row.find("td", class_="st-adr"); adr = td_adr.get_text(strip=True) if td_adr else "0"
        td_rat = row.find("td", class_="st-rating"); rating = td_rat.get_text(strip=True) if td_rat else "0"
        yield {"player_name": player_name, "player_id": player_id, "kills": kills,
               "headshots": headshots, "assists": assists, "flash_assists": flash_assists,
               "deaths": deaths, "adr": adr, "rating": rating}

def parse_one_json(file_path, date_str):
    """Parse a single match JSON and return list of player row dicts."""
    mapstatsid = os.path.splitext(os.path.basename(file_path))[0]
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return []

    html = get_html_content(data)
    if not html:
        return []

    soup = bs(html)
    map_name = get_map_name(soup)
    team_left_start = get_starting_side(soup)
    (fk_l, fk_r), (cl_l, cl_r) = get_firstkills_clutches(soup)
    team_left, team_right = get_teams(soup, (fk_l, fk_r), (cl_l, cl_r))
    match_format = get_match_format(soup)
    event_name = get_event_name(soup)
    team_tables = get_both_team_tables(soup)
    if not team_tables:
        return []

    rows = []
    for team_table in team_tables:
        th_name = team_table.find("th", class_="st-teamname")
        header_team_name = th_name.get_text(strip=True) if th_name else None
        if header_team_name == team_left["team_name"]:
            team = team_left; start_side = team_left_start
        elif header_team_name == team_right["team_name"]:
            team = team_right
            start_side = ("T" if team_left_start == "CT" else "CT" if team_left_start in ("CT","T") else "Unknown")
        else:
            team = {"team_name": header_team_name or "Unknown", "team_id": "Unknown",
                    "score": "0", "status": "lost", "first_kills": "0", "clutches_won": "0"}
            start_side = "Unknown"
        for stat in parse_player_rows(team_table):
            rows.append({
                **stat,
                "mapstatsid": mapstatsid,
                "date": date_str,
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
    return rows

# ── Load existing CSV to check for dupes ──
print(f"Loading existing CSV: {OUTPUT_CSV}")
existing_df = pd.read_csv(OUTPUT_CSV)
existing_ids = set(existing_df["mapstatsid"].astype(str).unique())
print(f"Existing rows: {len(existing_df)}, unique mapstatsids: {len(existing_ids)}")

# Pre-scan for any files already present
for folder_name in DATE_FOLDERS:
    folder_path = os.path.join(WATCH_BASE, folder_name)
    if os.path.isdir(folder_path):
        for fn in os.listdir(folder_path):
            if fn.endswith(".json"):
                parsed_files.add(os.path.join(folder_path, fn))

# Parse anything already there
print(f"\nPre-existing JSON files found: {len(parsed_files)}")
all_new_rows = []
for fpath in sorted(parsed_files):
    folder_name = os.path.basename(os.path.dirname(fpath))
    date_str = f"{folder_name[:4]}-{folder_name[4:6]}-{folder_name[6:8]}"
    mid = os.path.splitext(os.path.basename(fpath))[0]
    if mid in existing_ids:
        continue
    rows = parse_one_json(fpath, date_str)
    if rows:
        all_new_rows.extend(rows)
        existing_ids.add(mid)
        print(f"  Pre-parsed {mid} ({date_str}) -> {len(rows)} rows")

if all_new_rows:
    new_df = pd.DataFrame(all_new_rows)
    existing_df = pd.concat([existing_df, new_df], ignore_index=True)
    existing_df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"  Flushed {len(all_new_rows)} pre-existing rows to CSV. Total: {len(existing_df)}")
    all_new_rows = []

# ── Watch loop ──
print(f"\nWatching for new JSONs in: {WATCH_BASE}")
print(f"  Folders: {DATE_FOLDERS}")
print(f"  Poll interval: {POLL_INTERVAL}s, idle timeout: {IDLE_TIMEOUT}s")
print("=" * 60)

last_new_file_time = time.time()
total_parsed = 0
flush_buffer = []

while True:
    found_new = False

    for folder_name in DATE_FOLDERS:
        folder_path = os.path.join(WATCH_BASE, folder_name)
        if not os.path.isdir(folder_path):
            continue

        date_str = f"{folder_name[:4]}-{folder_name[4:6]}-{folder_name[6:8]}"

        for fn in sorted(os.listdir(folder_path)):
            if not fn.endswith(".json"):
                continue
            fpath = os.path.join(folder_path, fn)
            if fpath in parsed_files:
                continue

            # New file detected
            parsed_files.add(fpath)
            mid = os.path.splitext(fn)[0]

            if mid in existing_ids:
                print(f"  [skip] {mid} already in CSV")
                continue

            # Small delay to let file finish writing
            time.sleep(0.5)

            rows = parse_one_json(fpath, date_str)
            if rows:
                flush_buffer.extend(rows)
                existing_ids.add(mid)
                total_parsed += 1
                found_new = True
                last_new_file_time = time.time()
                print(f"  [LIVE] {date_str} | {mid} -> {len(rows)} players | buffer: {len(flush_buffer)} rows")

    # Flush buffer to CSV every few matches
    if flush_buffer and (len(flush_buffer) >= 50 or (time.time() - last_new_file_time > 10 and flush_buffer)):
        new_df = pd.DataFrame(flush_buffer)
        existing_df = pd.concat([existing_df, new_df], ignore_index=True)
        existing_df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
        print(f"  >> Flushed {len(flush_buffer)} rows to CSV. Total: {len(existing_df)}")
        flush_buffer = []

    # Check idle timeout
    idle_secs = time.time() - last_new_file_time
    if idle_secs > IDLE_TIMEOUT:
        # Final flush
        if flush_buffer:
            new_df = pd.DataFrame(flush_buffer)
            existing_df = pd.concat([existing_df, new_df], ignore_index=True)
            existing_df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
            print(f"  >> Final flush: {len(flush_buffer)} rows. Total: {len(existing_df)}")
        print(f"\nNo new files for {IDLE_TIMEOUT}s. Done!")
        print(f"Total matches parsed this session: {total_parsed}")
        break

    time.sleep(POLL_INTERVAL)
