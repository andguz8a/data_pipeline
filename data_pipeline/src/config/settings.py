from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
CLEAN_DIR = DATA_DIR / "clean"

SQL_DIR = BASE_DIR / "sql"

# ==========================================
# SOURCE FILES
# ==========================================

SOURCE_1_FILE = RAW_DIR / "data.csv"
SOURCE_2_FILE = RAW_DIR / "online_retail_II.xlsx"

# ==========================================
# OUTPUT FILES
# ==========================================

CLEAN_TRANSACTIONS_FILE = CLEAN_DIR / "transactions_clean.parquet"

# ==========================================
# DATABASE
# ==========================================

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

DATABASE_URL = (
    f"postgresql+psycopg2://"
    f"{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# ==========================================
# BUSINESS RULES
# ==========================================

UNKNOWN_CUSTOMER = "UNKNOWN"

MIN_VALID_PRICE = 0

RETURN_THRESHOLD = 0

TIMEZONE_STANDARD = "UTC"

# ==========================================
# AIRFLOW VARIABLES DEFAULTS
# ==========================================

PIPELINE_BATCH_SIZE = 10000

PIPELINE_OWNER = "anderson"

PIPELINE_RETRIES = 2