"""Order management models.

Mapped onto the split ``agrilink`` order schema (``managed = False``):
- ``orders``            — order header (buyer, status, totals)
- ``order_fulfilments`` — per-farmer fulfilment (status, subtotal)
- ``order_items``       — line items linking order + fulfilment + listing

Totals and status history are trigger-maintained in the database; Django must
not write ``line_total`` or the totals/history columns. See design doc §1.8–1.10.
"""
import uuid
from decimal import Decimal

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from buyers.models import BuyerProfile
from farmers.models import FarmerProfile
from products.models import ProductListing
from core.constants import ORDER_STATUSES, VALID_ORDER_TRANSITIONS

CURRENCY_SLE = "SLE"


class Order(models.Model):
    """An order placed by a buyer (header)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column="order_id")
    order_reference = models.CharField(max_length=40, unique=True, db_column="order_reference")
    buyer = models.ForeignKey(
        BuyerProfile, on_delete=models.PROTECT, related_name="orders", db_column="buyer_id"
    )
    delivery_address_id = models.BigIntegerField(null=True, blank=True, db_column="delivery_address_id")
    status = models.CharField(
        max_length=30, choices=[(s, s) for s in ORDER_STATUSES], default="Pending", db_column="status"
    )
    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"), db_column="subtotal")
    total_value = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"), db_column="total_value")
    currency_code = models.CharField(max_length=3, default=CURRENCY_SLE, db_column="currency_code")
    buyer_notes = models.TextField(null=True, blank=True, db_column="buyer_notes")
    placed_at = models.DateTimeField(default=timezone.now, db_column="placed_at")
    updated_at = models.DateTimeField(default=timezone.now, db_column="updated_at")
    completed_at = models.DateTimeField(null=True, blank=True, db_column="completed_at")
    cancelled_at = models.DateTimeField(null=True, blank=True, db_column="cancelled_at")

    class Meta:
        managed = False
        db_table = "orders"
        verbose_name = _("order")
        verbose_name_plural = _("orders")

    def __str__(self):
        return self.order_reference

    def transition_to(self, new_status):
        allowed = VALID_ORDER_TRANSITIONS.get(self.status, [])
        if new_status not in allowed:
            raise ValueError(
                f"Invalid order status transition from '{self.status}' to '{new_status}'"
            )
        self.status = new_status
        self.save(update_fields=["status"])

    def recalculate_totals(self):
        """Recompute header totals from line items.

        In production the ``trg_order_items_recalc_totals`` database trigger
        maintains ``subtotal``/``total_value``; this method performs the same
        calculation in the application layer so behaviour is deterministic
        (e.g. under the isolated test fixtures) and never diverges.
        """
        subtotal = Decimal("0.00")
        for item in self.items.all():
            subtotal += Decimal(str(item.quantity)) * Decimal(str(item.unit_price))
        subtotal = subtotal.quantize(Decimal("0.01"))
        self.subtotal = subtotal
        self.total_value = subtotal
        self.save(update_fields=["subtotal", "total_value"])


class OrderFulfilment(models.Model):
    """Per-farmer fulfilment of an order (``agrilink.order_fulfilments``)."""

    fulfilment_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column="fulfilment_id")
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="fulfilments", db_column="order_id")
    farmer = models.ForeignKey(
        FarmerProfile, on_delete=models.PROTECT, related_name="fulfilments", db_column="farmer_id"
    )
    status = models.CharField(max_length=30, default="Pending", db_column="status")
    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"), db_column="subtotal")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")
    updated_at = models.DateTimeField(default=timezone.now, db_column="updated_at")

    class Meta:
        managed = False
        db_table = "order_fulfilments"
        verbose_name = _("order fulfilment")
        verbose_name_plural = _("order fulfilments")

    def __str__(self):
        return f"OrderFulfilment({self.fulfilment_id})"


class OrderItem(models.Model):
    """A single line item within an order (``agrilink.order_items``)."""

    order_item_id = models.BigIntegerField(primary_key=True, db_column="order_item_id")
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items", db_column="order_id")
    fulfilment = models.ForeignKey(
        OrderFulfilment, on_delete=models.RESTRICT, related_name="items", db_column="fulfilment_id"
    )
    listing = models.ForeignKey(
        ProductListing, on_delete=models.RESTRICT, related_name="order_items", db_column="listing_id"
    )
    farmer = models.ForeignKey(
        FarmerProfile, on_delete=models.RESTRICT, related_name="order_items", db_column="farmer_id"
    )
    quantity = models.DecimalField(max_digits=14, decimal_places=3, db_column="quantity")
    unit = models.CharField(max_length=30, db_column="unit")
    unit_price = models.DecimalField(max_digits=14, decimal_places=2, db_column="unit_price")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")

    class Meta:
        managed = False
        db_table = "order_items"
        verbose_name = _("order item")
        verbose_name_plural = _("order items")

    def __str__(self):
        return f"OrderItem({self.order_item_id})"

    @property
    def line_total(self):
        """Generated column ``quantity * unit_price`` (read-only)."""
        return (Decimal(str(self.quantity)) * Decimal(str(self.unit_price))).quantize(Decimal("0.01"))

    @property
    def subtotal(self):
        return self.line_total


class OrderStatusHistory(models.Model):
    """Read-only mapping of ``agrilink.order_status_history``."""

    history_id = models.BigIntegerField(primary_key=True, db_column="history_id")
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="status_history", db_column="order_id")
    previous_status = models.CharField(max_length=30, null=True, blank=True, db_column="previous_status")
    new_status = models.CharField(max_length=30, db_column="new_status")
    changed_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="+", db_column="changed_by"
    )
    change_note = models.TextField(null=True, blank=True, db_column="change_note")
    changed_at = models.DateTimeField(db_column="changed_at")

    class Meta:
        managed = False
        db_table = "order_status_history"
        verbose_name = _("order status history")
        verbose_name_plural = _("order status histories")


class FulfilmentStatusHistory(models.Model):
    """Read-only mapping of ``agrilink.fulfilment_status_history``."""

    history_id = models.BigIntegerField(primary_key=True, db_column="history_id")
    fulfilment = models.ForeignKey(
        OrderFulfilment, on_delete=models.CASCADE, related_name="status_history", db_column="fulfilment_id"
    )
    previous_status = models.CharField(max_length=30, null=True, blank=True, db_column="previous_status")
    new_status = models.CharField(max_length=30, db_column="new_status")
    changed_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="+", db_column="changed_by"
    )
    change_note = models.TextField(null=True, blank=True, db_column="change_note")
    changed_at = models.DateTimeField(db_column="changed_at")

    class Meta:
        managed = False
        db_table = "fulfilment_status_history"
        verbose_name = _("fulfilment status history")
        verbose_name_plural = _("fulfilment status histories")