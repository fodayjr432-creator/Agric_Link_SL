"""Payment management business service.

Simulated payments and escrow. No real money is held or transferred;
mobile-money PINs are never requested or stored. Duplicate payment
processing is prevented and escrow release requires delivery confirmation.
"""
import uuid
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from core.exceptions import BusinessRuleError
from core.validators import require_positive_number, require_non_empty
from .models import Payment
from orders.models import Order
from accounts.services import AccountService


class PaymentService:
    @staticmethod
    @transaction.atomic
    def initiate_payment(order_id, amount, method):
        try:
            order = Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            raise BusinessRuleError(f"Order {order_id} does not exist")
        if Payment.objects.filter(order=order).exists():
            raise BusinessRuleError(f"A payment already exists for order {order_id}")
        amount = require_positive_number(amount, "amount")
        amount = Decimal(str(amount))
        method = require_non_empty(method, "method")
        if abs(amount - order.total_value) > Decimal("0.001"):
            raise BusinessRuleError(
                f"Payment amount {amount} does not match order total {order.total_value}"
            )
        payment = Payment.objects.create(
            payment_reference="PAY-" + uuid.uuid4().hex[:12],
            order=order,
            amount=amount,
            method=method,
            status="Pending",
        )
        return payment

    @staticmethod
    @transaction.atomic
    def simulate_payment_provider(payment_id, success=True):
        try:
            payment = Payment.objects.get(pk=payment_id)
        except Payment.DoesNotExist:
            raise BusinessRuleError(f"Payment {payment_id} does not exist")
        if payment.status != "Pending":
            raise BusinessRuleError(f"Payment {payment_id} is already processed")
        if success:
            payment.status = "Successful"
            payment.confirmed_at = timezone.now()
        else:
            payment.status = "Failed"
        payment.save(update_fields=["status", "confirmed_at", "updated_at"])
        return payment

    @staticmethod
    @transaction.atomic
    def hold_payment_escrow(payment_id):
        try:
            payment = Payment.objects.get(pk=payment_id)
        except Payment.DoesNotExist:
            raise BusinessRuleError(f"Payment {payment_id} does not exist")
        payment.mark_held()
        payment.save(update_fields=["held", "updated_at"])
        return payment

    @staticmethod
    @transaction.atomic
    def release_escrow(payment_id, delivery_confirmed=False):
        try:
            payment = Payment.objects.get(pk=payment_id)
        except Payment.DoesNotExist:
            raise BusinessRuleError(f"Payment {payment_id} does not exist")
        if not delivery_confirmed:
            raise BusinessRuleError(
                "Escrow release requires delivery confirmation"
            )
        payment.mark_released()
        payment.save(update_fields=["released", "released_at", "updated_at"])
        return payment

    @staticmethod
    @transaction.atomic
    def refund_payment(payment_id):
        try:
            payment = Payment.objects.get(pk=payment_id)
        except Payment.DoesNotExist:
            raise BusinessRuleError(f"Payment {payment_id} does not exist")
        if payment.status not in ("Successful", "Held"):
            raise BusinessRuleError(
                f"Cannot refund payment in status '{payment.status}'"
            )
        payment.status = "Refunded"
        payment.held = False
        payment.released = False
        payment.save(update_fields=["status", "held", "released", "updated_at"])
        return payment

    @staticmethod
    def get_payment(payment_id):
        try:
            return Payment.objects.get(pk=payment_id)
        except Payment.DoesNotExist:
            return None

    @staticmethod
    def get_payments_by_order(order_id):
        return Payment.objects.filter(order_id=order_id).order_by("-created_at")

    @staticmethod
    def get_successful_payments():
        return Payment.objects.filter(status="Successful")

    @staticmethod
    def get_released_payments():
        return Payment.objects.filter(released=True)
