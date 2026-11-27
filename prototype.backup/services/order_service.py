"""Order management service: full order lifecycle with stock validation."""

from typing import Optional, List
from config import generate_id, VALID_ORDER_TRANSITIONS
from models.order import Order, OrderItem
from models.product import ProductListing
from repositories.order_repository import OrderRepository
from repositories.product_repository import ListingRepository
from repositories.user_repository import UserRepository
from validation.business_rules import BusinessRules, BusinessRuleError
from validation.validators import require_positive_number, require_non_empty, ValidationError


class OrderService:
    def __init__(
        self,
        order_repo: OrderRepository,
        listing_repo: ListingRepository,
        user_repo: UserRepository,
        rules: BusinessRules,
    ):
        self.order_repo = order_repo
        self.listing_repo = listing_repo
        self.user_repo = user_repo
        self.rules = rules

    def create_order(
        self,
        buyer_id: str,
        items: List[dict],
    ) -> Order:
        """items: list of {listing_id, quantity}"""
        self.rules.require_active_user(buyer_id)
        self.rules.require_buyer(self.user_repo.get(buyer_id))

        if not items:
            raise BusinessRuleError("Order must contain at least one item")

        order_items: List[OrderItem] = []
        for entry in items:
            listing_id = require_non_empty(entry.get("listing_id"), "listing_id")
            quantity = require_positive_number(entry.get("quantity"), "quantity")

            listing = self.listing_repo.get(listing_id)
            if listing is None:
                raise BusinessRuleError(f"Product listing {listing_id} does not exist")
            self.rules.validate_listing_available(listing)
            self.rules.validate_stock_sufficient(listing, quantity)

            order_item = OrderItem(
                id=generate_id("item_"),
                order_id="",  # set after order creation
                listing_id=listing_id,
                farmer_id=listing.farmer_id,
                quantity=quantity,
                unit_price=listing.price_per_unit,
            )
            order_items.append(order_item)

        order = Order(
            id=generate_id("ord_"),
            order_reference=generate_id("ORD-"),
            buyer_id=buyer_id,
            status="Pending",
        )
        # assign order_id to items
        for item in order_items:
            item.order_id = order.id
        for item in order_items:
            order.add_item(item)

        self.order_repo.add(order)

        # deduct stock immediately at order creation (pending)
        for entry in items:
            listing = self.listing_repo.get(entry["listing_id"])
            listing.deduct_stock(entry["quantity"])
            self.listing_repo.update(listing)

        return order

    def accept_order_item(self, order_id: str, item_id: str, farmer_id: str) -> Order:
        order = self._get_order(order_id)
        self.rules.require_active_user(farmer_id)
        self.rules.require_farmer(self.user_repo.get(farmer_id))

        item = self._find_item(order, item_id)
        self.rules.require_order_item_owner(order, item, farmer_id)

        if order.status != "Pending":
            raise BusinessRuleError(
                f"Cannot accept order in status '{order.status}'"
            )
        order.transition_to("Accepted")
        self.order_repo.update(order)
        return order

    def reject_order_item(self, order_id: str, item_id: str, farmer_id: str) -> Order:
        order = self._get_order(order_id)
        self.rules.require_active_user(farmer_id)
        self.rules.require_farmer(self.user_repo.get(farmer_id))

        item = self._find_item(order, item_id)
        self.rules.require_order_item_owner(order, item, farmer_id)

        if order.status != "Pending":
            raise BusinessRuleError(
                f"Cannot reject order in status '{order.status}'"
            )
        # Restock all items since order is fully rejected
        for entry_item in order.items:
            listing = self.listing_repo.get(entry_item.listing_id)
            if listing:
                listing.restock(entry_item.quantity)
                self.listing_repo.update(listing)
        order.transition_to("Rejected")
        self.order_repo.update(order)
        return order

    def cancel_order(self, order_id: str, buyer_id: str) -> Order:
        order = self._get_order(order_id)
        self.rules.require_active_user(buyer_id)
        if order.buyer_id != buyer_id:
            raise BusinessRuleError("Buyer is not authorised to cancel this order")

        if order.status not in ("Pending", "Accepted", "Payment Pending"):
            raise BusinessRuleError(
                f"Cannot cancel order in status '{order.status}'"
            )
        # Restock all items
        for item in order.items:
            listing = self.listing_repo.get(item.listing_id)
            if listing:
                listing.restock(item.quantity)
                self.listing_repo.update(listing)
        order.transition_to("Cancelled")
        self.order_repo.update(order)
        return order

    def get_order(self, order_id: str) -> Optional[Order]:
        return self.order_repo.get(order_id)

    def get_orders_by_buyer(self, buyer_id: str) -> List[Order]:
        self.rules.require_active_user(buyer_id)
        return self.order_repo.get_by_buyer(buyer_id)

    def get_orders_by_farmer(self, farmer_id: str) -> List[Order]:
        self.rules.require_active_user(farmer_id)
        self.rules.require_farmer(self.user_repo.get(farmer_id))
        result = []
        for order in self.order_repo.get_all():
            if any(item.farmer_id == farmer_id for item in order.items):
                result.append(order)
        return result

    def get_all_orders(self) -> List[Order]:
        return self.order_repo.get_all()

    def transition_order_status(self, order_id: str, new_status: str) -> Order:
        order = self._get_order(order_id)
        order.transition_to(new_status)
        self.order_repo.update(order)
        return order

    def _get_order(self, order_id: str) -> Order:
        order = self.order_repo.get(order_id)
        if order is None:
            raise BusinessRuleError(f"Order {order_id} does not exist")
        return order

    def _find_item(self, order: Order, item_id: str) -> OrderItem:
        for item in order.items:
            if item.id == item_id:
                return item
        raise BusinessRuleError(f"Order item {item_id} not found in order {order_id}")
