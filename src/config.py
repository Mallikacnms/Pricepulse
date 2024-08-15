import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # Reads the .env file in the project root

WATCHLIST_PATH = Path(os.getenv("WATCHLIST_PATH", "data/watchlist.csv"))
API_BASE_URL = os.getenv("API_BASE_URL", "https://api.frankfurter.app/latest")
API_TIMEOUT_SECONDS = int(os.getenv("API_TIMEOUT_SECONDS", "5"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_FILE = Path(os.getenv("LOG_FILE", "logs/pricepulse.log"))
DB_PATH = Path(os.getenv("DB_PATH", "data/pricepulse.db"))
REPORT_DIR = Path(os.getenv("REPORT_DIR", "reports"))