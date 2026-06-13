from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class AppConfig:
    application_name: str
    chat_model: str
    instructions: str
    embedding_model: str
    database_path: str
    log_level: str


class ConfigLoader:
    """Loads application settings and creates defaults when needed."""

    DEFAULT_CONFIG: dict[str, Any] = {
        "application_name": "PyMate",
        "chat_model": "gpt-4.1",
        "instructions": "Du bist mein persönlicher Agent – mit trockenem Humor.",
        "embedding_model": "text-embedding-3-small",
        "database_path": "data/pymate.db",
        "log_level": "INFO",
    }

    def __init__(self, config_path: Path) -> None:
        self._config_path = config_path

    def load(self) -> AppConfig:
        if not self._config_path.exists():
            self._create_default_config()
        try:
            data = json.loads(self._config_path.read_text(encoding="utf-8"))
            merged = {**self.DEFAULT_CONFIG, **data}
            return AppConfig(**merged)
        except (OSError, json.JSONDecodeError, TypeError) as error:
            raise RuntimeError(f"Unable to load configuration: {error}") from error

    def _create_default_config(self) -> None:
        self._config_path.parent.mkdir(parents=True, exist_ok=True)
        self._config_path.write_text(
            json.dumps(self.DEFAULT_CONFIG, indent=2) + "\n",
            encoding="utf-8",
        )
