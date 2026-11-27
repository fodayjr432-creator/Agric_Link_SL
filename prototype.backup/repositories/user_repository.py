"""User repository with username/email lookup helpers."""

from typing import Optional, List
from models.user import User
from repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self):
        super().__init__(User)

    def get_by_username(self, username: str) -> Optional[User]:
        for user in self.get_all():
            if user.username == username:
                return user
        return None

    def get_by_email(self, email: str) -> Optional[User]:
        for user in self.get_all():
            if user.email == email:
                return user
        return None

    def get_by_role(self, role: str) -> List[User]:
        return [u for u in self.get_all() if u.role == role]

    def get_active_by_role(self, role: str) -> List[User]:
        return [u for u in self.get_by_role(role) if u.is_active]
