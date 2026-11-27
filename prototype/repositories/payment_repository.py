"""Payment repository with order lookup helpers."""

from typing import Optional, List
from models.payment import Payment
from repositories.base_repository import BaseRepository


class PaymentRepository(BaseRepository[Payment]):
    def __init__(self):
        super().__init__(Payment)

    def get_by_order(self, order_id: str) -> List[Payment]:
        return [p for p in self.get_all() if p.order_id == order_id]

    def get_by_status(self, status: str) -> List[Payment]:
        return [p for p in self.get_all() if p.status == status]
