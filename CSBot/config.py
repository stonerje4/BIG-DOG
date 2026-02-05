"""
CSBot — Centralized Path Configuration
========================================
All paths for the CS2 ML betting pipeline live here.
Update these if you move data around.
"""

import os

# ── Project root ──────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# ── Legacy data locations (where your existing data actually lives) ───
# These point to where the files are RIGHT NOW on disk.
# Once you migrate data into CSBot/data/, update these to the new paths.
LEGACY_BASE = r"C:\Users\Stoner2\Desktop\My Carear Is more important I guess\memories\All CS DATA"

# ── Raw data ──────────────────────────────────────────────────────────
# Match list JSONs (matchDetails-YYYY-MM-DD.json)
RAW_MATCH_LISTS = os.path.join(LEGACY_BASE, "All_Games")

# Individual match stat HTML/JSON files organized by date folder (YYYYMMDD/)
RAW_MATCH_JSON = os.path.join(LEGACY_BASE, "All_Games_Json")

# Team ranking JSON snapshots
RAW_RANKING_JSON = os.path.join(LEGACY_BASE, "teamRankingJSON")

# Older processed games (alternate scrape location)
GAMES_ALREADY_DIR = os.path.join(LEGACY_BASE, "GAMES ALREADY TO EXCEL")

# ── Processed data ────────────────────────────────────────────────────
# Combined match data (all months merged)
COMBINED_DATA_XLSX = os.path.join(RAW_MATCH_JSON, "combined_data.xlsx")

# Team rankings master file
RANKINGS_MASTER_XLSX = os.path.join(LEGACY_BASE, "teamRankingMaster.xlsx")

# Additional team stats (OpK, MultiK, 5v4%, 4v5%, Traded%, ADR, FA)
ADDITIONAL_TEAM_STATS_XLSX = os.path.join(LEGACY_BASE, "additional team stats.xlsx")

# ── Model outputs ─────────────────────────────────────────────────────
MODEL_OUTPUTS_DIR = os.path.join(LEGACY_BASE, "model_outputs")

# Feature-engineered dataset (output of data_prep, input to training)
MATCH_DATASET_CSV = os.path.join(MODEL_OUTPUTS_DIR, "match_dataset_with_rolling_opp_and_ranks.csv")

# Best logistic regression model
BEST_LOGIT_MODEL = os.path.join(MODEL_OUTPUTS_DIR, "best_logit_pipeline.joblib")
BEST_LOGIT_FEATURES = os.path.join(MODEL_OUTPUTS_DIR, "best_logit_feature_cols.json")

# Best overall model (logit vs RF comparison)
BEST_MODEL = os.path.join(MODEL_OUTPUTS_DIR, "best_pipeline.joblib")
BEST_FEATURES = os.path.join(MODEL_OUTPUTS_DIR, "best_feature_cols.json")

# Artifact snapshots (parquet files used by prediction script)
ARTIFACT_DIR = os.path.join(MODEL_OUTPUTS_DIR, "artifacts")

# Player rating windows snapshot
PLAYER_RATING_SNAPSHOT = os.path.join(MODEL_OUTPUTS_DIR, "player_rating_windows_snapshot.csv")

# ── Upcoming games ────────────────────────────────────────────────────
UPCOMING_DIR = os.path.join(LEGACY_BASE, "upcoming games")
UPCOMING_MATCHES_CSV = os.path.join(UPCOMING_DIR, "upcoming_matches.csv")
PREDICTED_PROBS_CSV = os.path.join(UPCOMING_DIR, "predicted_probs.csv")
PREDICTED_FEATURES_CSV = os.path.join(UPCOMING_DIR, "predicted_features.csv")
STARTER_PLAYERS_JSON = os.path.join(UPCOMING_DIR, "starter_players.json")
TEAM_NAMES_JSON = os.path.join(UPCOMING_DIR, "team_names.json")
UPCOMING_TEAMS_DIR = os.path.join(UPCOMING_DIR, "teams")

# ── Scraping ──────────────────────────────────────────────────────────
# FlareSolverr endpoint (for bypassing Cloudflare)
FLARESOLVERR_URL = "http://localhost:8191/v1"

# Delay between HLTV requests (milliseconds)
HLTV_REQUEST_DELAY_MS = 5500
HLTV_RANDOM_SLEEP_MIN_MS = 3000
HLTV_RANDOM_SLEEP_MAX_MS = 3500

# ── Model hyperparameters (current best) ──────────────────────────────
MODEL_CONFIG = {
    "solver": "saga",
    "penalty": "elasticnet",
    "l1_ratio": 0.95,
    "C": 0.08,
    "max_iter": 2000,
    "random_state": 42,
    "test_fraction": 0.20,
    "rolling_window": 15,
    "top_pct": 0.10,      # X-Factor threshold
    "bot_pct": 0.10,      # Shitter threshold
    "min_3m": 10,          # Min games for 3-month window
    "min_6m": 18,          # Min games for 6-month window
    "min_12m": 30,         # Min games for 12-month window
    "elo_k": 20,
    "elo_init": 1500,
}

# ── Future: Odds & Discord ────────────────────────────────────────────
# PRIZEPICKS_URL = ""
# UNDERDOG_URL = ""
# DISCORD_BOT_TOKEN = ""
# DISCORD_CHANNEL_ID = ""
