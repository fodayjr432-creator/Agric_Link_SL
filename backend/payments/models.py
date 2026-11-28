"""Payment management models."""
import uuid
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from core.constants import PAYMENT_STATUSES_WITH_ESCROW


class Payment(models.Model):
    """Simulated payment record associated with an order."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment_reference = models.CharField(
        _("payment reference"), max_length=50, unique=True
    )
    order = models.OneToOneField(
        "orders.Order", on_delete=models.PROTECT, related_name="payment"
    )
    amount = models.DecimalField(
        _("amount"), max_digits=12, decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
    )
    method = models.CharField(_("method"), max_length=100)
    status = models.CharField(
        _("status"),
        max_length=20,
        choices=[(s, s) for s in PAYMENT_STATUSES_WITH_ESCROW],
        default="Pending",
    )
    held = models.BooleanField(_("held"), default=False)
    released = models.BooleanField(_("released"), default=False)
    confirmed_at = models.DateTimeField(_("confirmed at"), null=True, blank=True)
    released_at = models.DateTimeField(_("released at"), null=True, blank=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        db_table = "payments_payment"
        verbose_name = _("payment")
        verbose_name_plural = _("payments")
        indexes = [
            models.Index(fields=["order"], name="payments_payment_order_idx"),
            models.Index(fields=["status"], name="payments_payment_status_idx"),
            models.Index(fields=["held"], name="payments_payment_held_idx"),
            models.Index(fields=["released"], name="payments_payment_released_idx"),
        ]

    def __str__(self):
        return self.payment_reference

    def mark_held(self):
        if self.status != "Successful":
            raise ValueError("Only successful payments can be held in escrow")
        self.held = True
        self.status = "Held"
        self.save(update_fields=["held", "status", "updated_at"])

    def mark_released(self):
        if not self.held:
            raise ValueError("Payment must be held before it can be released")
        if self.released:
            raise ValueError("Payment has already been released")
        from django.utils import timezone

        self.released = True
        self.status = "Released"
        self.released_at = timezone.now()
        self.save(update_fields=["released", "status", "released_at", "updated_at"])
