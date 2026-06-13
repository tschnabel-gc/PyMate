from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from models.memory_item import Base, MemoryItem


class MemoryRepository:
    """Provides persistence operations for memory items."""

    def __init__(self, database_path: Path) -> None:
        database_path.parent.mkdir(parents=True, exist_ok=True)
        self._engine = create_engine(f"sqlite:///{database_path}")
        self._session_factory = sessionmaker(
            bind=self._engine,
            expire_on_commit=False,
        )

    def initialize_database(self) -> None:
        Base.metadata.create_all(self._engine)

    def add_memory(
        self,
        title: str,
        content: str,
        source: str | None = None,
        embedding_model: str | None = None,
        embedding: list[float] | None = None,
    ) -> MemoryItem:
        item = MemoryItem(
            title=title,
            content=content,
            source=source,
            embedding_model=embedding_model,
            embedding=json.dumps(embedding) if embedding is not None else None,
        )
        with self._session_factory() as session:
            session.add(item)
            session.commit()
        return item

    def get_memory(self, memory_id: int) -> MemoryItem | None:
        with self._session_factory() as session:
            return session.get(MemoryItem, memory_id)

    def list_memories(self) -> Sequence[MemoryItem]:
        statement = select(MemoryItem).order_by(MemoryItem.created_at.desc())
        with self._session_factory() as session:
            return session.scalars(statement).all()

    def delete_memory(self, memory_id: int) -> bool:
        with self._session_factory() as session:
            item = session.get(MemoryItem, memory_id)
            if item is None:
                return False
            session.delete(item)
            session.commit()
            return True

    def search_memories_stub(self, query: str) -> Sequence[MemoryItem]:
        del query
        return []

