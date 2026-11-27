"""Order repository with buyer and status helpers."""

from typing import Optional, List
from models.order import Order
from repositories.base_repository import BaseRepository


class OrderRepository(BaseRepository[Order]):
    def __init__(self):
        super().__init__(Order)

    def get_by_buyer(self, buyer_id: str) -> List[Order]:
        return [o for o in self.get_all() if o.buyer_id == buyer_id]

    def get_by_status(self, status: str) -> List[Order]:
        return [o for o in self.get_all() if o.status == status]

    def get_all_orders(self) -> List[Order]:
        return self.get_all()
