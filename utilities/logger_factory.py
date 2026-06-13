from __future__ import annotations

import logging
from pathlib import Path

from rich.logging import RichHandler


class LoggerFactory:
    """Creates consistently configured application loggers."""

    @staticmethod
    def create(name: str, log_path: Path, level: str = "INFO") -> logging.Logger:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, level.upper(), logging.INFO))
        logger.propagate = False
        if logger.handlers:
            return logger

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        console_handler = RichHandler(show_time=True, show_level=True, show_path=False)
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        return logger

