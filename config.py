from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
EXPORTS = BASE / "powerbi_exports"
RAW_CSV = DATA / "ev_charging_sessions_raw.csv"
CLEAN_CSV = DATA / "ev_charging_clean.csv"
DATABASE = DATA / "ev_charging.db"
SQL_FILE = BASE / "03_sql_queries.sql"

START_DATE = "2025-01-01"
END_DATE = "2025-06-30"
PERIOD_DAYS = 181
TEST_START = "2025-05-01"

DATA.mkdir(exist_ok=True)
EXPORTS.mkdir(exist_ok=True)
