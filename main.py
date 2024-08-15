# from pathlib import Path

# from src.api_client import fetch_exchange_rate
# from src.reader import load_watchlist


# def is_alert_triggered(current_rate: float, target_rate: float, alert_when: str) -> bool:
#     if alert_when == "below":
#         return current_rate <= target_rate
#     return current_rate >= target_rate


# def main() -> None:
#     watchlist_path = Path("data/watchlist.csv")
#     items = load_watchlist(watchlist_path)

#     print(f"Loaded {len(items)} valid items from watchlist.\n")

#     for item in items:
#         base = item["base"]
#         target = item["target"]
#         live_rate = fetch_exchange_rate(base, target)

#         if live_rate is None:
#             continue

#         triggered = is_alert_triggered(live_rate, item["target_rate"], item["alert_when"])
#         status = "ALERT" if triggered else "OK"

#         print(
#             f"[{status}] {base}->{target} | "
#             f"Live: {live_rate:.2f} | Target ({item['alert_when']}): {item['target_rate']:.2f}"
#         )


# if __name__ == "__main__":
#     main()


from src.scraper import scrape_deals

import logging

from src.api_client import fetch_exchange_rate
from src.config import WATCHLIST_PATH
from src.logger import setup_logging
from src.reader import load_watchlist

logger = logging.getLogger(__name__)


def is_alert_triggered(current_rate: float, target_rate: float, alert_when: str) -> bool:
    if alert_when == "below":
        return current_rate <= target_rate
    return current_rate >= target_rate


def main() -> None:
    setup_logging()
    logger.info("Starting PricePulse run")

    items = load_watchlist(WATCHLIST_PATH)
    alerts_count = 0

    for item in items:
        base = item["base"]
        target = item["target"]
        live_rate = fetch_exchange_rate(base, target)

        if live_rate is None:
            continue

        triggered = is_alert_triggered(live_rate, item["target_rate"], item["alert_when"])
        if triggered:
            alerts_count += 1
            logger.warning(
                "ALERT: %s->%s is %.2f (target %s %.2f)",
                base, target, live_rate, item["alert_when"], item["target_rate"],
            )
        else:
            logger.info(
                "OK: %s->%s is %.2f (target %s %.2f)",
                base, target, live_rate, item["alert_when"], item["target_rate"],
            )
    deals = scrape_deals(max_price=20.0)
    for deal in deals:
        logger.info("DEAL FOUND: %s (£%.2f)", deal["title"], deal["price"])
    logger.info("Run finished. Checked %d items, triggered %d alert(s).", len(items), alerts_count)


if __name__ == "__main__":
    main()