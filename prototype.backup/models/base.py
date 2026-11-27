"""Base entity class for the AgriLink SL prototype."""

from datetime import datetime, timezone
from typing import Any, Dict, Optional


class BaseEntity:
    def __init__(self, id: str):
        self.id = id
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.updated_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {}
        for key, value in self.__dict__.items():
            if hasattr(value, "to_dict"):
                data[key] = value.to_dict()
            else:
                data[key] = value
        return data

    def touch(self):
        self.updated_at = datetime.now(timezone.utc).isoformat()
