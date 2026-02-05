"""
Shared HLTV match HTML parsing functions.
Extracted from live_parser.py / parse_and_union_aug24.py.
"""

import json, os, re
from bs4 import BeautifulSoup, SoupStrainer

USE_STRAINER = True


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
