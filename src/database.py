import logging
import sqlite3
from pathlib import Path

logger = logging.getLogger(__name__)


def init_db(db_path: Path) -> None:
    """Create the SQLite database and rate_history table if they don't exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS rate_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                base_currency TEXT NOT NULL,
                target_currency TEXT NOT NULL,
                live_rate REAL NOT NULL,
                target_rate REAL NOT NULL,
                alert_when TEXT NOT NULL,
                status TEXT NOT NULL,
                checked_at TEXT NOT NULL
            )
            """
        )
    logger.debug("Database initialized at %s", db_path)


def get_last_rate(db_path: Path, base: str, target: str) -> float | None:
    """Fetch the most recent live_rate saved for a currency pair."""
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT live_rate
            FROM rate_history
            WHERE base_currency = ? AND target_currency = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (base, target),
        )
        row = cursor.fetchone()
        return float(row[0]) if row else None


def save_rate_check(db_path: Path, record: dict) -> None:
    """Insert a single rate check record into the database."""
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO rate_history (
                base_currency, target_currency, live_rate,
                target_rate, alert_when, status, checked_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["base"],
                record["target"],
                record["live_rate"],
                record["target_rate"],
                record["alert_when"],
                record["status"],
                record["checked_at"],
            ),
        )