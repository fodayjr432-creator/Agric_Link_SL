"""Payment and escrow models.

Mapped onto ``agrilink.payments``, ``agrilink.escrow_transactions`` and
``agrilink.payment_allocations`` (``managed = False``).

The live ``payments.status`` CHECK forbids ``Held``/``Released``; escrow is
represented by ``escrow_transactions`` rows plus the ``held``/``released``
booleans. See design doc R4.
"""
import uuid
from decimal import Decimal

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from orders.models import Order, OrderFulfilment
from core.constants import PAYMENT_STATUSES

CURRENCY_SLE = "SLE"


class Payment(models.Model):
    """Simulated payment record associated with an order (one per order)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column="payment_id")
    payment_reference = models.CharField(max_length=50, unique=True, db_column="payment_reference")
    order = models.OneToOneField(
        Order, on_delete=models.PROTECT, related_name="payment", db_column="order_id"
    )
    amount = models.DecimalField(max_digits=14, decimal_places=2, db_column="amount")
    currency_code = models.CharField(max_length=3, default=CURRENCY_SLE, db_column="currency_code")
    method = models.CharField(max_length=40, db_column="method")
    status = models.CharField(
        max_length=20, choices=[(s, s) for s in PAYMENT_STATUSES], default="Pending", db_column="status"
    )
    held = models.BooleanField(default=False, db_column="held")
    released = models.BooleanField(default=False, db_column="released")
    provider_reference = models.CharField(max_length=160, null=True, blank=True, db_column="provider_reference")
    is_simulated = models.BooleanField(default=True, db_column="is_simulated")
    initiated_at = models.DateTimeField(default=timezone.now, db_column="initiated_at")
    confirmed_at = models.DateTimeField(null=True, blank=True, db_column="confirmed_at")
    released_at = models.DateTimeField(null=True, blank=True, db_column="released_at")
    updated_at = models.DateTimeField(default=timezone.now, db_column="updated_at")

    class Meta:
        managed = False
        db_table = "payments"
        verbose_name = _("payment")
        verbose_name_plural = _("payments")

    def __str__(self):
        return self.payment_reference


class EscrowTransaction(models.Model):
    """Read/write mapping of ``agrilink.escrow_transactions``."""

    escrow_transaction_id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, db_column="escrow_transaction_id"
    )
    payment = models.ForeignKey(
        Payment, on_delete=models.RESTRICT, related_name="escrow_transactions", db_column="payment_id"
    )
    fulfilment = models.ForeignKey(
        OrderFulfilment, on_delete=models.RESTRICT, null=True, blank=True, related_name="escrow_transactions", db_column="fulfilment_id"
    )
    transaction_type = models.CharField(max_length=20, db_column="transaction_type")
    amount = models.DecimalField(max_digits=14, decimal_places=2, db_column="amount")
    currency_code = models.CharField(max_length=3, default=CURRENCY_SLE, db_column="currency_code")
    related_user_id = models.ForeignKey(
        "accounts.User", on_delete=models.RESTRICT, null=True, blank=True, related_name="+", db_column="related_user_id"
    )
    reference_note = models.TextField(null=True, blank=True, db_column="reference_note")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")

    class Meta:
        managed = False
        db_table = "escrow_transactions"
        verbose_name = _("escrow transaction")
        verbose_name_plural = _("escrow transactions")


class PaymentAllocation(models.Model):
    """Read/write mapping of ``agrilink.payment_allocations`` (per-fulfilment split)."""

    allocation_id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, db_column="allocation_id"
    )
    payment = models.ForeignKey(
        Payment, on_delete=models.RESTRICT, related_name="allocations", db_column="payment_id"
    )
    fulfilment = models.ForeignKey(
        OrderFulfilment, on_delete=models.RESTRICT, related_name="allocations", db_column="fulfilment_id"
    )
    amount = models.DecimalField(max_digits=14, decimal_places=2, db_column="amount")
    currency_code = models.CharField(max_length=3, default=CURRENCY_SLE, db_column="currency_code")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")

    class Meta:
        managed = False
        db_table = "payment_allocations"
        verbose_name = _("payment allocation")
        verbose_name_plural = _("payment allocations")