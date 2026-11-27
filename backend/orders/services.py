"""Order management business service.

Full order lifecycle with stock validation, status transitions and
ownership rules, mirroring the prototype OrderService. All mutating
operations run inside a database transaction.
"""
import uuid

from django.db import transaction
from django.utils import timezone

from core.exceptions import BusinessRuleError
from core.validators import require_positive_number, require_non_empty
from .models import Order, OrderItem
from products.models import ProductListing
from accounts.services import AccountService


class OrderService:
    @staticmethod
    def _get_order(order_id):
        try:
            return Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            raise BusinessRuleError(f"Order {order_id} does not exist")

    @staticmethod
    def _find_item(order, item_id):
        for item in order.items.all():
            if str(item.id) == str(item_id):
                return item
        raise BusinessRuleError(f"Order item {item_id} not found in order {order.id}")

    @staticmethod
    @transaction.atomic
    def create_order(buyer_id, items):
        from accounts.models import User
        user = AccountService.get_user(buyer_id)
        if user is None:
            raise BusinessRuleError(f"User with id {buyer_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_buyer():
            raise BusinessRuleError(
                f"User {user.username} ({user.role}) is not authorised to place orders"
            )

        if not items:
            raise BusinessRuleError("Order must contain at least one item")

        order_items = []
        for entry in items:
            listing_id = require_non_empty(entry.get("listing_id"), "listing_id")
            quantity = require_positive_number(entry.get("quantity"), "quantity")

            listing = ProductListing.objects.filter(pk=listing_id).first()
            if listing is None:
                raise BusinessRuleError(f"Product listing {listing_id} does not exist")
            if not listing.is_active:
                raise BusinessRuleError(f"Listing '{listing.product_name}' is not active")
            if listing.quantity_available <= 0:
                raise BusinessRuleError(
                    f"Listing '{listing.product_name}' is out of stock"
                )
            if quantity > listing.quantity_available:
                raise BusinessRuleError(
                    f"Insufficient stock: requested {quantity} {listing.unit}, "
                    f"available {listing.quantity_available} {listing.unit}"
                )

            order_items.append({
                "listing": listing,
                "quantity": quantity,
                "unit_price": listing.price_per_unit,
                "farmer": listing.farmer,
            })

        order = Order.objects.create(
            order_reference="ORD-" + uuid.uuid4().hex[:12],
            buyer=user.buyer_profile,
            status="Pending",
        )
        for entry in order_items:
            OrderItem.objects.create(
                order=order,
                listing=entry["listing"],
                farmer=entry["farmer"],
                quantity=entry["quantity"],
                unit_price=entry["unit_price"],
            )
        order.recalculate_totals()

        # deduct stock immediately at order creation (pending)
        for entry in order_items:
            listing = entry["listing"]
            listing.deduct_stock(entry["quantity"])

        return order

    @staticmethod
    @transaction.atomic
    def accept_order_item(order_id, item_id, farmer_id):
        order = OrderService._get_order(order_id)
        from accounts.models import User
        user = AccountService.get_user(farmer_id)
        if user is None:
            raise BusinessRuleError(f"User with id {farmer_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_farmer():
            raise BusinessRuleError(
                f"User {user.username} ({user.role}) is not authorised for farmer operation"
            )

        item = OrderService._find_item(order, item_id)
        if str(item.farmer_id) != str(user.farmer_profile.id):
            raise BusinessRuleError(
                f"Farmer is not authorised to manage order item {item.id}"
            )

        if order.status != "Pending":
            raise BusinessRuleError(
                f"Cannot accept order in status '{order.status}'"
            )
        order.transition_to("Accepted")
        return order

    @staticmethod
    @transaction.atomic
    def reject_order_item(order_id, item_id, farmer_id):
        order = OrderService._get_order(order_id)
        from accounts.models import User
        user = AccountService.get_user(farmer_id)
        if user is None:
            raise BusinessRuleError(f"User with id {farmer_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_farmer():
            raise BusinessRuleError(
                f"User {user.username} ({user.role}) is not authorised for farmer operation"
            )

        item = OrderService._find_item(order, item_id)
        if str(item.farmer_id) != str(user.farmer_profile.id):
            raise BusinessRuleError(
                f"Farmer is not authorised to manage order item {item.id}"
            )

        if order.status != "Pending":
            raise BusinessRuleError(
                f"Cannot reject order in status '{order.status}'"
            )
        # Restock all items since order is fully rejected
        for entry_item in order.items.all():
            listing = ProductListing.objects.filter(pk=entry_item.listing_id).first()
            if listing:
                listing.restock(entry_item.quantity)
        order.transition_to("Rejected")
        return order

    @staticmethod
    @transaction.atomic
    def cancel_order(order_id, buyer_id):
        order = OrderService._get_order(order_id)
        from accounts.models import User
        user = AccountService.get_user(buyer_id)
        if user is None:
            raise BusinessRuleError(f"User with id {buyer_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if str(order.buyer_id) != str(user.buyer_profile.id):
            raise BusinessRuleError("Buyer is not authorised to cancel this order")

        if order.status not in ("Pending", "Accepted", "Payment Pending"):
            raise BusinessRuleError(
                f"Cannot cancel order in status '{order.status}'"
            )
        # Restock all items
        for item in order.items.all():
            listing = ProductListing.objects.filter(pk=item.listing_id).first()
            if listing:
                listing.restock(item.quantity)
        order.transition_to("Cancelled")
        return order

    @staticmethod
    def get_order(order_id):
        try:
            return Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            return None

    @staticmethod
    def get_orders_by_buyer(buyer_id):
        user = AccountService.get_user(buyer_id)
        if user is None:
            raise BusinessRuleError(f"User with id {buyer_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        return Order.objects.filter(buyer__user_id=buyer_id).order_by("-created_at")

    @staticmethod
    def get_orders_by_farmer(farmer_id):
        from accounts.models import User
        user = AccountService.get_user(farmer_id)
        if user is None:
            raise BusinessRuleError(f"User with id {farmer_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_farmer():
            raise BusinessRuleError(
                f"User {user.username} ({user.role}) is not authorised for farmer operation"
            )
        result = []
        for order in Order.objects.all():
            if any(str(item.farmer_id) == str(user.farmer_profile.id) for item in order.items.all()):
                result.append(order)
        return result

    @staticmethod
    def get_all_orders():
        return Order.objects.all().order_by("-created_at")

    @staticmethod
    @transaction.atomic
    def transition_order_status(order_id, new_status):
        order = OrderService._get_order(order_id)
        order.transition_to(new_status)
        return order
