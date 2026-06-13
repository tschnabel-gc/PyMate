from __future__ import annotations

from collections.abc import Sequence

from models.memory_item import MemoryItem
from repositories.memory_repository import MemoryRepository
from services.embedding_service import EmbeddingService


class MemoryService:
    """Coordinates memory persistence and optional embedding creation."""

    def __init__(
        self,
        repository: MemoryRepository,
        embedding_service: EmbeddingService,
    ) -> None:
        self._repository = repository
        self._embedding_service = embedding_service

    def initialize_database(self) -> None:
        self._repository.initialize_database()

    def add_memory(
        self,
        title: str,
        content: str,
        source: str | None = None,
    ) -> MemoryItem:
        title = title.strip()
        content = content.strip()
        if not title or not content:
            raise ValueError("Title and content are required.")
        embedding = self._embedding_service.create_embedding(content)
        return self._repository.add_memory(
            title=title,
            content=content,
            source=source.strip() if source else None,
            embedding_model=(self._embedding_service.model if embedding else None),
            embedding=embedding,
        )

    def get_memory(self, memory_id: int) -> MemoryItem | None:
        return self._repository.get_memory(memory_id)

    def list_memories(self) -> Sequence[MemoryItem]:
        return self._repository.list_memories()

    def delete_memory(self, memory_id: int) -> bool:
        return self._repository.delete_memory(memory_id)

    def search_memories(self, query: str) -> Sequence[MemoryItem]:
        return self._repository.search_memories_stub(query)

