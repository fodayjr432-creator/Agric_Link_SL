"""Base repository interface for storage-agnostic data access."""

from typing import TypeVar, Generic, Optional, List, Type
from models.base import BaseEntity
from storage.prototype_storage import storage

T = TypeVar("T", bound=BaseEntity)


class BaseRepository(Generic[T]):
    """Generic repository wrapping the prototype in-memory storage."""

    def __init__(self, entity_type: Type[T]):
        self._entity_type = entity_type

    def add(self, entity: T) -> T:
        storage.add(entity)
        return entity

    def get(self, entity_id: str) -> Optional[T]:
        return storage.get(self._entity_type, entity_id)

    def get_all(self) -> List[T]:
        return storage.get_all(self._entity_type)

    def update(self, entity: T) -> T:
        storage.update(entity)
        return entity

    def remove(self, entity_id: str):
        storage.remove(self._entity_type, entity_id)

    def count(self) -> int:
        return storage.count(self._entity_type)

    def clear(self):
        storage.clear()
