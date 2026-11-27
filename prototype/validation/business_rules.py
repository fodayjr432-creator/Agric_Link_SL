"""Central business rules engine for the AgriLink SL prototype.

These rules are mandatory and are enforced by the service layer, not the UI.
"""

from typing import Optional
from models.user import User
from models.product import ProductListing
from models.order import Order, OrderItem
from models.payment import Payment
from models.delivery import Delivery
from repositories.user_repository import UserRepository
from repositories.product_repository import ListingRepository
from repositories.order_repository import OrderRepository
from repositories.payment_repository import PaymentRepository
from validation.validators import ValidationError


class BusinessRuleError(ValueError):
    """Raised when a mandatory business rule is violated."""


class BusinessRules:
    def __init__(
        self,
        user_repo: UserRepository,
        listing_repo: ListingRepository,
        order_repo: OrderRepository,
        payment_repo: PaymentRepository,
    ):
        self.user_repo = user_repo
        self.listing_repo = listing_repo
        self.order_repo = order_repo
        self.payment_repo = payment_repo

    # ---- Rule 1 & 2: unique id and authorised role ----
    def require_active_user(self, user_id: str) -> User:
        user = self.user_repo.get(user_id)
        if user is None:
            raise BusinessRuleError(f"User with id {user_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        return user

    def require_role(self, user: User, role: str):
        if not user.has_role(role):
            raise BusinessRuleError(
                f"User {user.username} ({user.role}) is not authorised for {role} operation"
            )

    # ---- Rule 3: only farmers create listings ----
    def require_farmer(self, user: User):
        self.require_role(user, "farmer")

    # ---- Rule 4: only buyers place orders ----
    def require_buyer(self, user: User):
        self.require_role(user, "buyer")

    # ---- Rule 5 & 6: cannot order unavailable / insufficient stock ----
    def validate_listing_available(self, listing: ProductListing):
        if not listing.is_active:
            raise BusinessRuleError(f"Listing '{listing.product_name}' is not active")
        if listing.quantity_available <= 0:
            raise BusinessRuleError(
                f"Listing '{listing.product_name}' is out of stock"
            )

    def validate_stock_sufficient(self, listing: ProductListing, quantity: float):
        if quantity <= 0:
            raise BusinessRuleError("Order quantity must be greater than zero")
        if quantity > listing.quantity_available:
            raise BusinessRuleError(
                f"Insufficient stock: requested {quantity} {listing.unit}, "
                f"available {listing.quantity_available} {listing.unit}"
            )

    # ---- Rule 7: order totals calculated automatically ----
    def validate_order_totals(self, order: Order):
        expected_subtotal = sum(i.subtotal for i in order.items)
        if abs(order.subtotal - expected_subtotal) > 0.001:
            raise BusinessRuleError("Order subtotal does not match item subtotals")

    # ---- Rule 8 & 9: valid buyer and listing references ----
    def validate_order_references(self, buyer_id: str, listing_id: str):
        self.require_active_user(buyer_id)
        listing = self.listing_repo.get(listing_id)
        if listing is None:
            raise BusinessRuleError(f"Product listing {listing_id} does not exist")

    # ---- Rule 10: only authorised farmer accepts/rejects own items ----
    def require_order_item_owner(self, order: Order, item: OrderItem, farmer_id: str):
        if item.farmer_id != farmer_id:
            raise BusinessRuleError(
                f"Farmer is not authorised to manage order item {item.id}"
            )

    # ---- Rule 11 & 12: payment references valid order, no double processing ----
    def validate_payment_order(self, order_id: str):
        order = self.order_repo.get(order_id)
        if order is None:
            raise BusinessRuleError(f"Order {order_id} does not exist")
        return order

    def prevent_duplicate_payment(self, order_id: str):
        existing = self.payment_repo.get_by_order(order_id)
        if existing:
            raise BusinessRuleError(f"A payment already exists for order {order_id}")

    # ---- Rule 13: delivery references valid order ----
    def validate_delivery_order(self, order_id: str):
        order = self.order_repo.get(order_id)
        if order is None:
            raise BusinessRuleError(f"Order {order_id} does not exist")
        return order

    # ---- Rule 14: suitable available transporter ----
    def require_available_transporter(self, user: User):
        self.require_role(user, "transporter")
        if user is not None and hasattr(user, "profile") and user.profile is not None:
            if user.profile.availability_status != "available":
                raise BusinessRuleError("Transporter is not available for assignment")
