"""Order management business service.

Full order lifecycle with stock validation, status transitions and
ownership rules, mirroring the prototype OrderService. All mutating
operations run inside a database transaction.
"""
import uuid
from collections import defaultdict
from decimal import Decimal

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction

from core.exceptions import BusinessRuleError
from core.audit import record_activity
from core.validators import require_positive_number, require_non_empty
from .models import Order, OrderItem, OrderFulfilment
from products.models import ProductListing
from accounts.services import AccountService


class OrderService:
    @staticmethod
    def _get_order(order_id, *, lock=False):
        try:
            queryset = Order.objects.select_for_update() if lock else Order.objects
            return queryset.get(pk=order_id)
        except Order.DoesNotExist:
            raise BusinessRuleError(f"Order {order_id} does not exist")

    @staticmethod
    def _find_item(order, item_id):
        for item in order.items.all():
            if str(item.order_item_id) == str(item_id):
                return item
        raise BusinessRuleError(f"Order item {item_id} not found in order {order.id}")

    @staticmethod
    def _restock_order(order):
        quantities = defaultdict(Decimal)
        for item in order.items.all():
            quantities[item.listing_id] += item.quantity
        listings = ProductListing.objects.select_for_update().filter(
            pk__in=quantities.keys()
        ).order_by("pk")
        for listing in listings:
            listing.restock(quantities[listing.id])

    @staticmethod
    @transaction.atomic
    def create_order(buyer_id, items):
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

        parsed_items = []
        quantities_by_listing = defaultdict(Decimal)
        for entry in items:
            listing_id = require_non_empty(entry.get("listing_id"), "listing_id")
            quantity = require_positive_number(entry.get("quantity"), "quantity")
            parsed_items.append((listing_id, quantity))
            quantities_by_listing[listing_id] += quantity

        try:
            locked_listings = list(
                ProductListing.objects.select_for_update()
                .filter(pk__in=quantities_by_listing.keys())
                .order_by("pk")
            )
        except DjangoValidationError as exc:
            raise BusinessRuleError("One or more product listing IDs are invalid") from exc
        listings_by_id = {str(listing.id): listing for listing in locked_listings}

        if len(listings_by_id) != len(quantities_by_listing):
            missing_id = next(
                listing_id for listing_id in quantities_by_listing
                if listing_id not in listings_by_id
            )
            raise BusinessRuleError(f"Product listing {missing_id} does not exist")

        for listing_id, requested_quantity in quantities_by_listing.items():
            listing = listings_by_id[listing_id]
            if not listing.is_active:
                raise BusinessRuleError(f"Listing '{listing.product_name}' is not active")
            if listing.quantity_available <= 0:
                raise BusinessRuleError(f"Listing '{listing.product_name}' is out of stock")
            if requested_quantity > listing.quantity_available:
                raise BusinessRuleError(
                    f"Insufficient stock: requested {requested_quantity} {listing.unit}, "
                    f"available {listing.quantity_available} {listing.unit}"
                )

        order_items = []
        for listing_id, quantity in parsed_items:
            listing = listings_by_id[listing_id]
            if listing is None:
                raise BusinessRuleError(f"Product listing {listing_id} does not exist")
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
        # The live schema splits an order into per-farmer fulfilments; create one
        # fulfilment per distinct farmer, then attach each line item to it.
        fulfilments_by_farmer = {}
        for entry in order_items:
            farmer = entry["farmer"]
            if farmer.pk not in fulfilments_by_farmer:
                fulfilments_by_farmer[farmer.pk] = OrderFulfilment.objects.create(
                    order=order, farmer=farmer, status="Pending",
                )
        for entry in order_items:
            OrderItem.objects.create(
                order=order,
                fulfilment=fulfilments_by_farmer[entry["farmer"].pk],
                listing=entry["listing"],
                farmer=entry["farmer"],
                quantity=entry["quantity"],
                unit=entry["listing"].unit,
                unit_price=entry["unit_price"],
            )
        order.recalculate_totals()

        # deduct stock immediately at order creation (pending)
        for listing_id, quantity in quantities_by_listing.items():
            listings_by_id[listing_id].deduct_stock(quantity)

        record_activity(user.id, "order_created", "order", order.id)
        return order

    @staticmethod
    @transaction.atomic
    def accept_order_item(order_id, item_id, farmer_id):
        order = OrderService._get_order(order_id, lock=True)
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
        farmer_profile = getattr(user, "farmer_profile", None)
        if farmer_profile is None or str(item.farmer_id) != str(farmer_profile.id):
            raise BusinessRuleError(
                f"Farmer is not authorised to manage order item {item.order_item_id}"
            )

        if order.status != "Pending":
            raise BusinessRuleError(
                f"Cannot accept order in status '{order.status}'"
            )
        order.transition_to("Accepted")
        record_activity(user.id, "order_item_accepted", "order", order.id)
        return order

    @staticmethod
    @transaction.atomic
    def reject_order_item(order_id, item_id, farmer_id):
        order = OrderService._get_order(order_id, lock=True)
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
        farmer_profile = getattr(user, "farmer_profile", None)
        if farmer_profile is None or str(item.farmer_id) != str(farmer_profile.id):
            raise BusinessRuleError(
                f"Farmer is not authorised to manage order item {item.order_item_id}"
            )

        if order.status != "Pending":
            raise BusinessRuleError(
                f"Cannot reject order in status '{order.status}'"
            )
        # Restock all items since order is fully rejected
        OrderService._restock_order(order)
        order.transition_to("Rejected")
        record_activity(user.id, "order_rejected", "order", order.id)
        return order

    @staticmethod
    @transaction.atomic
    def cancel_order(order_id, buyer_id):
        order = OrderService._get_order(order_id, lock=True)
        user = AccountService.get_user(buyer_id)
        if user is None:
            raise BusinessRuleError(f"User with id {buyer_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_buyer():
            raise BusinessRuleError("Only buyers can cancel orders")
        if str(order.buyer_id) != str(user.buyer_profile.id):
            raise BusinessRuleError("Buyer is not authorised to cancel this order")

        if order.status not in ("Pending", "Accepted", "Payment Pending"):
            raise BusinessRuleError(
                f"Cannot cancel order in status '{order.status}'"
            )
        # Restock all items
        OrderService._restock_order(order)
        order.transition_to("Cancelled")
        record_activity(user.id, "order_cancelled", "order", order.id)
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
        if not user.is_buyer():
            raise BusinessRuleError("Only buyers can view buyer orders")
        return Order.objects.filter(buyer__user_id=buyer_id).order_by("-placed_at")

    @staticmethod
    def get_orders_by_farmer(farmer_id):
        user = AccountService.get_user(farmer_id)
        if user is None:
            raise BusinessRuleError(f"User with id {farmer_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_farmer():
            raise BusinessRuleError(
                f"User {user.username} ({user.role}) is not authorised for farmer operation"
            )
        farmer_profile = getattr(user, "farmer_profile", None)
        if farmer_profile is None:
            raise BusinessRuleError("Farmer profile not found")
        result = []
        for order in Order.objects.all():
            if any(
                str(item.farmer_id) == str(farmer_profile.id)
                for item in order.items.all()
            ):
                result.append(order)
        return result

    @staticmethod
    def get_all_orders():
        return Order.objects.all().order_by("-placed_at")

