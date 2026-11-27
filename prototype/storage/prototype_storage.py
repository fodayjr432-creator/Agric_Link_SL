"""In-memory prototype data store.

Records are held in memory only and will not survive application restarts.
This repository abstraction is designed to be replaced with a PostgreSQL-backed
implementation in later engineering stages.
"""

from typing import Dict, List, TypeVar, Generic, Optional, Type
from models.base import BaseEntity

T = TypeVar("T", bound=BaseEntity)


class PrototypeStorage:
    """Central in-memory store keyed by entity type and entity id."""

    def __init__(self):
        self._stores: Dict[str, Dict[str, BaseEntity]] = {}

    def _store(self, entity_type: str) -> Dict[str, BaseEntity]:
        return self._stores.setdefault(entity_type, {})

    def add(self, entity: BaseEntity):
        store = self._store(type(entity).__name__)
        if entity.id in store:
            raise ValueError(f"{type(entity).__name__} with id {entity.id} already exists")
        store[entity.id] = entity

    def get(self, entity_type: Type[T], entity_id: str) -> Optional[T]:
        store = self._store(entity_type.__name__)
        return store.get(entity_id)

    def get_all(self, entity_type: Type[T]) -> List[T]:
        return list(self._store(entity_type.__name__).values())

    def update(self, entity: BaseEntity):
        store = self._store(type(entity).__name__)
        if entity.id not in store:
            raise ValueError(f"{type(entity).__name__} with id {entity.id} not found")
        store[entity.id] = entity

    def remove(self, entity_type: Type[T], entity_id: str):
        store = self._store(entity_type.__name__)
        if entity_id not in store:
            raise ValueError(f"{entity_type.__name__} with id {entity_id} not found")
        del store[entity_id]

    def clear(self):
        self._stores.clear()

    def count(self, entity_type: Type[T]) -> int:
        return len(self._store(entity_type.__name__))


# Singleton storage instance
storage = PrototypeStorage()
