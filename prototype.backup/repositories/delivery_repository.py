"""Delivery repository with order and transporter helpers."""

from typing import Optional, List
from models.delivery import Delivery
from repositories.base_repository import BaseRepository


class DeliveryRepository(BaseRepository[Delivery]):
    def __init__(self):
        super().__init__(Delivery)

    def get_by_order(self, order_id: str) -> List[Delivery]:
        return [d for d in self.get_all() if d.order_id == order_id]

    def get_by_transporter(self, transporter_id: str) -> List[Delivery]:
        return [d for d in self.get_all() if d.transporter_id == transporter_id]

    def get_by_status(self, status: str) -> List[Delivery]:
        return [d for d in self.get_all() if d.status == status]

    def get_pending_assignment(self) -> List[Delivery]:
        return self.get_by_status("Pending Assignment")
