from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
BA_RAW_DIR = RAW_DIR / "ba"
PROCESSED_DIR = DATA_DIR / "processed"
MANUAL_DIR = DATA_DIR / "manual"
DB_DIR = PROJECT_ROOT / "db"
DB_PATH = DB_DIR / "data_jobs.duckdb"
SQL_DIR = PROJECT_ROOT / "sql"