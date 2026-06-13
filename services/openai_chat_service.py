from __future__ import annotations

from collections.abc import Iterator
import logging

from openai import OpenAI, OpenAIError


class ChatServiceError(RuntimeError):
    """Raised when a chat request cannot be completed."""


class OpenAIChatService:
    """Streams text responses from the OpenAI Responses API."""

    GREETING_PROMPT = (
        "Begrüße Tim mit genau einem kurzen Satz. Die Begrüßung soll jedes Mal "
        "anders, trocken-humorvoll und leicht abfällig sein, aber nicht verletzend. "
        "Stelle keine Frage."
    )

    def __init__(
        self,
        api_key: str | None,
        model: str,
        instructions: str,
        logger: logging.Logger,
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._instructions = instructions
        self._logger = logger

    def stream_chat(self, prompt: str) -> Iterator[str]:
        return self._stream_response(prompt)

    def stream_greeting(self) -> Iterator[str]:
        """Stream a short, varied greeting for a new chat session."""
        return self._stream_response(self.GREETING_PROMPT)

    def _stream_response(self, prompt: str) -> Iterator[str]:
        if not prompt.strip():
            raise ChatServiceError("Please enter a non-empty prompt.")
        if not self._api_key:
            raise ChatServiceError(
                "OPENAI_API_KEY is not configured. Add it to .env or the environment."
            )

        self._logger.info("Starting streamed chat request with model %s", self._model)
        try:
            client = OpenAI(api_key=self._api_key)
            stream = client.responses.create(
                model=self._model,
                instructions=self._instructions,
                input=prompt,
                stream=True,
            )
            for event in stream:
                if event.type == "response.output_text.delta":
                    yield event.delta
        except OpenAIError as error:
            self._logger.exception("OpenAI chat request failed")
            raise ChatServiceError(f"OpenAI request failed: {error}") from error
