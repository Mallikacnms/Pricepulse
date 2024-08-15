import logging
from logging.handlers import RotatingFileHandler

from src.config import LOG_FILE, LOG_LEVEL


def setup_logging() -> None:
    """Configure root logging for console and rotating file output."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1_000_000,  # Rotate after 1 MB
        backupCount=3,       # Keep up to 3 old log files
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(LOG_LEVEL)
    root_logger.handlers.clear()  # Avoid duplicate logs if called twice
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)