from __future__ import annotations

import logging

from openai import OpenAI, OpenAIError


class EmbeddingService:
    """Creates embeddings while keeping the provider replaceable."""

    def __init__(
        self,
        api_key: str | None,
        model: str,
        logger: logging.Logger,
    ) -> None:
        self._api_key = api_key
        self.model = model
        self._logger = logger

    def create_embedding(self, text: str) -> list[float] | None:
        if not self._api_key:
            self._logger.info("Skipping embedding because OPENAI_API_KEY is missing")
            return None
        try:
            response = OpenAI(api_key=self._api_key).embeddings.create(
                model=self.model,
                input=text,
            )
            return response.data[0].embedding
        except OpenAIError:
            self._logger.exception("Embedding request failed")
            return None

