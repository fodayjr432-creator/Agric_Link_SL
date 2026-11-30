"""Delivery and logistics models.

Mapped onto ``agrilink.deliveries`` and ``agrilink.delivery_status_history``
(``managed = False``). A delivery is linked to an ``order_fulfilment`` (per
farmer), not directly to an order. ``buyer_confirmed_at`` is intentionally not
mapped yet — the column is added in Phase 8.3d (design doc R2).
"""
import uuid
from decimal import Decimal

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from orders.models import OrderFulfilment
from transporters.models import TransporterProfile
from core.constants import DELIVERY_STATUSES, VALID_DELIVERY_TRANSITIONS

CURRENCY_SLE = "SLE"


class Delivery(models.Model):
    """A delivery assignment for an order fulfilment."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column="delivery_id")
    delivery_reference = models.CharField(max_length=50, unique=True, db_column="delivery_reference")
    fulfilment = models.ForeignKey(
        OrderFulfilment, on_delete=models.PROTECT, related_name="deliveries", db_column="fulfilment_id"
    )
    transporter = models.ForeignKey(
        TransporterProfile,
        on_delete=models.PROTECT,
        related_name="deliveries",
        null=True,
        blank=True,
        db_column="transporter_id",
    )
    pickup_location = models.TextField(db_column="pickup_location")
    destination = models.TextField(db_column="destination")
    estimated_cost = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal("0.00"), db_column="estimated_cost"
    )
    currency_code = models.CharField(max_length=3, default=CURRENCY_SLE, db_column="currency_code")
    status = models.CharField(
        max_length=30,
        choices=[(s, s) for s in DELIVERY_STATUSES],
        default="Pending Assignment",
        db_column="status",
    )
    confirmed_at = models.DateTimeField(null=True, blank=True, db_column="confirmed_at")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")
    updated_at = models.DateTimeField(default=timezone.now, db_column="updated_at")

    class Meta:
        managed = False
        db_table = "deliveries"
        verbose_name = _("delivery")
        verbose_name_plural = _("deliveries")

    def __str__(self):
        return self.delivery_reference

    def transition_to(self, new_status):
        allowed = VALID_DELIVERY_TRANSITIONS.get(self.status, [])
        if new_status not in allowed:
            raise ValueError(
                f"Invalid delivery status transition from '{self.status}' to '{new_status}'"
            )
        from django.utils import timezone

        self.status = new_status
        if new_status == "Delivered":
            self.confirmed_at = timezone.now()
        self.save(update_fields=["status", "confirmed_at"])


class DeliveryStatusHistory(models.Model):
    """Read-only mapping of ``agrilink.delivery_status_history``."""

    history_id = models.BigIntegerField(primary_key=True, db_column="history_id")
    delivery = models.ForeignKey(
        Delivery, on_delete=models.CASCADE, related_name="status_history", db_column="delivery_id"
    )
    previous_status = models.CharField(max_length=30, null=True, blank=True, db_column="previous_status")
    new_status = models.CharField(max_length=30, db_column="new_status")
    changed_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="+", db_column="changed_by"
    )
    notes = models.TextField(null=True, blank=True, db_column="notes")
    changed_at = models.DateTimeField(db_column="changed_at")

    class Meta:
        managed = False
        db_table = "delivery_status_history"
        verbose_name = _("delivery status history")
        verbose_name_plural = _("delivery status histories")