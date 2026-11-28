"""Order management models."""
import uuid
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from core.constants import ORDER_STATUSES, VALID_ORDER_TRANSITIONS


class Order(models.Model):
    """An order placed by a buyer, containing one or more order items."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_reference = models.CharField(
        _("order reference"), max_length=50, unique=True
    )
    buyer = models.ForeignKey(
        "buyers.BuyerProfile",
        on_delete=models.PROTECT,
        related_name="orders",
    )
    status = models.CharField(
        _("status"),
        max_length=30,
        choices=[(s, s) for s in ORDER_STATUSES],
        default="Pending",
    )
    subtotal = models.DecimalField(
        _("subtotal"), max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    total_value = models.DecimalField(
        _("total value"), max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        db_table = "orders_order"
        verbose_name = _("order")
        verbose_name_plural = _("orders")
        indexes = [
            models.Index(fields=["buyer"], name="orders_order_buyer_idx"),
            models.Index(fields=["status"], name="orders_order_status_idx"),
            models.Index(fields=["order_reference"], name="orders_order_reference_idx"),
        ]

    def __str__(self):
        return self.order_reference

    def recalculate_totals(self):
        total = sum((item.subtotal for item in self.items.all()), Decimal("0.00"))
        self.subtotal = total
        self.total_value = total
        self.save(update_fields=["subtotal", "total_value", "updated_at"])

    def transition_to(self, new_status):
        allowed = VALID_ORDER_TRANSITIONS.get(self.status, [])
        if new_status not in allowed:
            raise ValueError(
                f"Invalid order status transition from '{self.status}' to '{new_status}'"
            )
        self.status = new_status
        self.save(update_fields=["status", "updated_at"])


class OrderItem(models.Model):
    """A single item within an order, referencing a produce listing."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(
        Order, on_delete=models.PROTECT, related_name="items"
    )
    listing = models.ForeignKey(
        "products.ProductListing", on_delete=models.PROTECT, related_name="order_items"
    )
    farmer = models.ForeignKey(
        "farmers.FarmerProfile", on_delete=models.PROTECT, related_name="order_items"
    )
    quantity = models.DecimalField(
        _("quantity"), max_digits=12, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    unit_price = models.DecimalField(
        _("unit price"), max_digits=12, decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)

    class Meta:
        db_table = "orders_orderitem"
        verbose_name = _("order item")
        verbose_name_plural = _("order items")
        indexes = [
            models.Index(fields=["order"], name="orders_item_order_idx"),
            models.Index(fields=["listing"], name="orders_item_listing_idx"),
            models.Index(fields=["farmer"], name="orders_item_farmer_idx"),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gt=0), name="order_item_quantity_positive"),
            models.CheckConstraint(condition=Q(unit_price__gte=0), name="order_item_price_nonnegative"),
        ]

    def __str__(self):
        return f"OrderItem({self.id})"

    @property
    def subtotal(self):
        return (Decimal(str(self.quantity)) * Decimal(str(self.unit_price))).quantize(Decimal("0.01"))
