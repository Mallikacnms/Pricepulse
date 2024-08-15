import csv
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def load_watchlist(file_path: Path) -> list[dict]:
    """Read watchlist CSV and return a list of valid watch items."""
    if not file_path.exists():
        raise FileNotFoundError(f"Watchlist file not found: {file_path}")

    items: list[dict] = []

    with file_path.open(mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row_num, row in enumerate(reader, start=2):
            try:
                item = {
                    "base": row["base_currency"].strip().upper(),
                    "target": row["target_currency"].strip().upper(),
                    "target_rate": float(row["target_rate"].strip()),
                    "alert_when": row["alert_when"].strip().lower(),
                }

                if item["alert_when"] not in {"above", "below"}:
                    logger.warning("Row %d skipped: invalid alert_when '%s'", row_num, item["alert_when"])
                    continue

                items.append(item)
            except (ValueError, KeyError) as err:
                logger.warning("Row %d skipped: invalid data (%s)", row_num, err)

    logger.info("Loaded %d valid items from %s", len(items), file_path)
    return items