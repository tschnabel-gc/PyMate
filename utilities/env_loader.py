from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


class EnvLoader:
    """Loads local environment variables without exposing secrets."""

    def __init__(self, env_path: Path) -> None:
        self._env_path = env_path

    def load(self) -> None:
        load_dotenv(dotenv_path=self._env_path, override=False)

    @staticmethod
    def get_openai_api_key() -> str | None:
        return os.getenv("OPENAI_API_KEY")

