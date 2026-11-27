"""Administration and reporting service."""

from typing import List, Dict
from repositories.user_repository import UserRepository
from repositories.product_repository import ListingRepository
from repositories.order_repository import OrderRepository
from repositories.payment_repository import PaymentRepository
from services.notification_service import NotificationService


class ReportingService:
    def __init__(
        self,
        user_repo: UserRepository,
        listing_repo: ListingRepository,
        order_repo: OrderRepository,
        payment_repo: PaymentRepository,
        notification_service: NotificationService,
    ):
        self.user_repo = user_repo
        self.listing_repo = listing_repo
        self.order_repo = order_repo
        self.payment_repo = payment_repo
        self.notification_service = notification_service

    def total_farmers(self) -> int:
        return len(self.user_repo.get_by_role("farmer"))

    def total_buyers(self) -> int:
        return len(self.user_repo.get_by_role("buyer"))

    def total_transporters(self) -> int:
        return len(self.user_repo.get_by_role("transporter"))

    def total_active_listings(self) -> int:
        return len(self.listing_repo.get_available())

    def total_orders(self) -> int:
        return len(self.order_repo.get_all())

    def completed_orders(self) -> int:
        return len([o for o in self.order_repo.get_all() if o.status == "Completed"])

    def pending_orders(self) -> int:
        return len([o for o in self.order_repo.get_all() if o.status == "Pending"])

    def total_recorded_sales(self) -> float:
        return sum(o.total_value for o in self.order_repo.get_all() if o.status == "Completed")

    def total_successful_payments(self) -> int:
        return len([p for p in self.payment_repo.get_all() if p.status == "Successful"])

    def delivery_performance(self) -> Dict:
        # placeholder using order statuses as delivery proxy
        orders = self.order_repo.get_all()
        delivered = len([o for o in orders if o.status == "Delivered"])
        completed = len([o for o in orders if o.status == "Completed"])
        total = len(orders)
        return {
            "total_orders": total,
            "delivered": delivered,
            "completed": completed,
            "completion_rate": (completed / total * 100) if total else 0.0,
        }

    def generate_report(self) -> Dict:
        return {
            "total_registered_farmers": self.total_farmers(),
            "total_registered_buyers": self.total_buyers(),
            "total_transporters": self.total_transporters(),
            "total_active_listings": self.total_active_listings(),
            "total_orders": self.total_orders(),
            "completed_orders": self.completed_orders(),
            "pending_orders": self.pending_orders(),
            "total_recorded_sales": self.total_recorded_sales(),
            "total_successful_simulated_payments": self.total_successful_payments(),
            "delivery_performance": self.delivery_performance(),
        }
