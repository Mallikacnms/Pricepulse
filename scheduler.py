import logging
import time
import schedule

from main import main as run_pricepulse
from src.logger import setup_logging

logger = logging.getLogger(__name__)


def job() -> None:
    logger.info("Scheduled trigger fired.")
    try:
        run_pricepulse()
    except Exception as err:
        # Never let one failed run kill the entire scheduler loop
        logger.exception("Scheduled run failed: %s", err)


def start_scheduler() -> None:
    setup_logging()
    logger.info("PricePulse scheduler started. Press Ctrl+C to stop.")

    # Run once immediately, then every 30 seconds (change to .day.at("09:00") for daily runs)
    job()
    schedule.every(30).seconds.do(job)

    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Scheduler stopped cleanly by user.")


if __name__ == "__main__":
    start_scheduler()