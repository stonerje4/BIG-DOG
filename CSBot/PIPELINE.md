# CS2 ML Betting Pipeline

```
SCRAPE  -->  JSON to CSV  -->  DATA PREP  -->  TRAIN MODEL  -->  PREDICT  -->  BET
  (1)           (2)              (3)            (4)              (5)         (6)
```

---

## 1_scraping/ — Scrape HLTV Match Data

**Code:**
- `scrape_matches.test.ts` — Pulls completed match stats from HLTV for a date range. Uses `hltv` npm package + FlareSolverr (Cloudflare bypass).
- `package.json` — Node.js dependencies

**How to run:** Set `startDate`/`endDate` at top of the .ts file, then `npx jest --runInBand`
**Needs:** Node.js, FlareSolverr running on localhost:8191

**Outputs → `1_scraping/outputs/`**
- Match list JSONs per day (`matchDetails-YYYY-MM-DD.json`)
- Individual match HTML/JSON files organized in date folders (`YYYYMMDD/*.json`)

---

## 2_json_to_csv/ — Parse Scraped HTML Into CSVs

**Code:**
- `json_to_csv.ipynb` — Reads raw JSON from Step 1, parses HTML with BeautifulSoup, extracts player-level stats (kills, headshots, assists, deaths, ADR, rating, first kills, clutches) per map.

**Outputs → `2_json_to_csv/outputs/`**
- Monthly CSVs: `CS_data_dump_YYYY-MM.csv`
- Combined Excel: `combined_data.xlsx`

---

## 3_data_prep/ — Feature Engineering

**Code:**
- `data_prep.ipynb` — The core feature engineering pipeline:
  - Loads combined_data.xlsx + teamRankingMaster.xlsx
  - Filters for MR13 format only
  - Normalizes stats per-round, aggregates player stats to team averages
  - Creates 15-game rolling windows + event-rolling stats
  - Merges team rankings (points, rank) via date lookup
  - Pairs teams into A vs B, computes all `diff_*` features
  - Labels players as X-Factor (top 10%) or Shitter (bottom 10%)
- `team_rankings.ipynb` — Converts ranking JSON snapshots into teamRankingMaster.xlsx

**Inputs:** combined_data.xlsx (from Step 2), ranking JSONs
**Outputs → `3_data_prep/outputs/`**
- `match_dataset_with_rolling_opp_and_ranks.csv` (~40MB feature dataset)
- `player_rating_windows_snapshot.csv`
- `teamRankingMaster.xlsx`

---

## 4_train_model/ — Train the ML Model

**Code:**
- `train_model.ipynb` — Production training script:
  - Builds strength features: Elo, WR15, WR5 (opponent-adjusted), Form
  - Joins additional team stats (OpK, MultiK, 5v4%, 4v5%, Traded%, ADR, FA)
  - 80/20 time-based train/test split
  - Sweeps logistic regression hyperparameters (SAGA + ElasticNet)
  - Saves best model + all parquet artifacts for prediction
- `train_model_old.ipynb` — Older version that also tests Random Forest (no teamstats)

**Current best:** Logit C=0.08, l1_ratio=0.95 | **Acc: 70.6% | AUC: 0.791**

**Inputs:** match_dataset CSV (from Step 3), additional team stats Excel
**Outputs → `4_train_model/outputs/`**
- `best_logit_pipeline.joblib` (trained model)
- `best_logit_feature_cols.json` (28 features)
- `artifacts/` — Elo, WR, form, rolling, player label parquet snapshots

---

## 5_predictions/ — Predict Upcoming Matches

**Code:**
- `predictions.ipynb` — Loads trained model + artifact snapshots, reads upcoming_matches.csv, looks up each team's current stats, runs model, calculates EV per dollar + long-term profit probability. Also has an explainer (top feature contributions per match) and a sanity checker.
- `debug_strengths.ipynb` — Checks strength data availability for upcoming teams

**Inputs:** Model + artifacts (from Step 4), upcoming_matches.csv (from Step 6)
**Outputs → `5_predictions/outputs/`**
- `predicted_probs.csv` (win probabilities + EV + best side)
- `predicted_features.csv` (feature snapshot for explainer)

---

## 6_upcoming_games/ — Build Upcoming Matches File

**Code:**
- `extract_teams.py` — Takes a CSV of team names from HLTV upcoming page, cleans it, outputs team_names.json
- `extract_rosters.py` — Reads team JSON files, extracts starter players, outputs starter_players.json

**Outputs → `6_upcoming_games/outputs/`**
- `team_names.json`
- `starter_players.json`
- `upcoming_matches.csv` (the file that feeds into Step 5)

---

## What Needs Building Next
- Automated odds scraping (was manual copy-paste from PrizePicks/Underdog)
- Speed optimization (odds were moving before bets got placed)
- Money line model (currently only predicts map winner)
- Discord bot (subscription picks service)

---

## Where Existing Data Lives (Before Migration)

| Data | Current Location |
|------|-----------------|
| Raw match JSONs | `memories/All CS DATA/All_Games_Json/` |
| Raw match lists | `memories/All CS DATA/All_Games/` |
| Ranking JSONs | `memories/All CS DATA/teamRankingJSON/` |
| Monthly CSVs | `memories/All CS DATA/All_Games_Json/CS_data_dump_*.csv` |
| Combined Excel | `memories/All CS DATA/All_Games_Json/combined_data.xlsx` |
| Rankings Master | `memories/All CS DATA/teamRankingMaster.xlsx` |
| Team Stats | `memories/All CS DATA/additional team stats.xlsx` |
| Model + Artifacts | `memories/All CS DATA/model_outputs/` (or `Desktop/All CS DATA/model_outputs/`) |
| Upcoming data | `memories/All CS DATA/upcoming games/` |
