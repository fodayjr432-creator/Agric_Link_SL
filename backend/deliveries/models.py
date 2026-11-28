"""Delivery and logistics models."""
import uuid
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from core.constants import DELIVERY_STATUSES, VALID_DELIVERY_TRANSITIONS


class Delivery(models.Model):
    """A delivery assignment for an order."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    delivery_reference = models.CharField(
        _("delivery reference"), max_length=50, unique=True
    )
    order = models.OneToOneField(
        "orders.Order", on_delete=models.PROTECT, related_name="deliveries"
    )
    transporter = models.ForeignKey(
        "transporters.TransporterProfile",
        on_delete=models.PROTECT,
        related_name="deliveries",
        null=True,
        blank=True,
    )
    pickup_location = models.CharField(_("pickup location"), max_length=255)
    destination = models.CharField(_("destination"), max_length=255)
    status = models.CharField(
        _("status"),
        max_length=30,
        choices=[(s, s) for s in DELIVERY_STATUSES],
        default="Pending Assignment",
    )
    estimated_cost = models.DecimalField(
        _("estimated cost"), max_digits=12, decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0"))],
    )
    confirmed_at = models.DateTimeField(_("confirmed at"), null=True, blank=True)
    buyer_confirmed_at = models.DateTimeField(
        _("buyer confirmed at"), null=True, blank=True
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        db_table = "deliveries_delivery"
        verbose_name = _("delivery")
        verbose_name_plural = _("deliveries")
        indexes = [
            models.Index(fields=["order"], name="deliveries_delivery_order_idx"),
            models.Index(fields=["transporter"], name="deliv_transporter_idx"),
            models.Index(fields=["status"], name="deliveries_delivery_status_idx"),
        ]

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
        self.save(update_fields=["status", "confirmed_at", "updated_at"])
