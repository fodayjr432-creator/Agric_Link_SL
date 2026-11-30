"""Payment and escrow workflows. All actions require the owning buyer."""
import uuid
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from accounts.services import AccountService
from core.exceptions import BusinessRuleError
from core.audit import record_activity
from core.validators import require_non_empty, require_positive_number
from deliveries.models import Delivery
from orders.models import Order
from orders.services import OrderService
from .models import Payment


class PaymentService:
    @staticmethod
    def _get_payment_for_buyer(payment_id, buyer_id, *, lock=False):
        query = Payment.objects.select_related("order__buyer__user")
        if lock:
            query = query.select_for_update()
        try:
            payment = query.get(pk=payment_id)
        except Payment.DoesNotExist:
            raise BusinessRuleError(f"Payment {payment_id} does not exist")
        user = AccountService.get_user(buyer_id)
        if user is None or not user.is_active or not user.is_buyer():
            raise BusinessRuleError("Only an active buyer can manage payments")
        if payment.order.buyer.user_id != user.id:
            raise BusinessRuleError("Buyer is not authorised to manage this payment")
        return payment

    @staticmethod
    @transaction.atomic
    def initiate_payment(order_id, amount, method, buyer_id):
        try:
            order = Order.objects.select_for_update().select_related("buyer__user").get(pk=order_id)
        except Order.DoesNotExist:
            raise BusinessRuleError(f"Order {order_id} does not exist")
        user = AccountService.get_user(buyer_id)
        if user is None or not user.is_active or not user.is_buyer():
            raise BusinessRuleError("Only an active buyer can initiate payment")
        if order.buyer.user_id != user.id:
            raise BusinessRuleError("Buyer is not authorised to pay for this order")
        if order.status != "Accepted":
            raise BusinessRuleError("Payment can only be initiated for an accepted order")
        if Payment.objects.filter(order=order).exists():
            raise BusinessRuleError(f"A payment already exists for order {order_id}")

        amount = Decimal(str(require_positive_number(amount, "amount")))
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
        order.transition_to("Payment Pending")
        record_activity(user.id, "payment_initiated", "payment", payment.id)
        return payment

    @staticmethod
    @transaction.atomic
    def simulate_payment_provider(payment_id, buyer_id, success=True):
        payment = PaymentService._get_payment_for_buyer(payment_id, buyer_id, lock=True)
        if payment.status != "Pending":
            raise BusinessRuleError(f"Payment {payment_id} is already processed")
        if payment.order.status != "Payment Pending":
            raise BusinessRuleError("Payment can only be processed while the order awaits payment")
        if success:
            payment.status = "Successful"
            payment.confirmed_at = timezone.now()
            payment.order.transition_to("Paid")
        else:
            payment.status = "Failed"
            payment.order.transition_to("Cancelled")
            OrderService._restock_order(payment.order)
        payment.save(update_fields=["status", "confirmed_at", "updated_at"])
        record_activity(buyer_id, "payment_provider_result", "payment", payment.id)
        return payment

    @staticmethod
    @transaction.atomic
    def hold_payment_escrow(payment_id, buyer_id):
        payment = PaymentService._get_payment_for_buyer(payment_id, buyer_id, lock=True)
        # ``payments.status`` CHECK forbids Held/Released; escrow is represented
        # by the ``held``/``released`` booleans (design doc R4).
        if payment.released:
            raise BusinessRuleError("Payment has already been released")
        payment.held = True
        payment.save(update_fields=["held", "updated_at"])
        record_activity(buyer_id, "payment_held", "payment", payment.id)
        return payment

    @staticmethod
    @transaction.atomic
    def release_escrow(payment_id, buyer_id):
        payment = PaymentService._get_payment_for_buyer(payment_id, buyer_id, lock=True)
        if not payment.held or payment.released:
            raise BusinessRuleError("Payment must be held in escrow before release")
        # Deliveries link to order_fulfilments (not the order header); require a
        # delivered fulfilment for this order. ``buyer_confirmed_at`` is not yet
        # mapped (Phase 8.3d), so buyer confirmation cannot be checked here.
        if not Delivery.objects.filter(
            fulfilment__order_id=payment.order_id,
            status="Delivered",
        ).exists():
            raise BusinessRuleError("Escrow release requires a delivered fulfilment")
        if payment.order.status != "Delivered":
            raise BusinessRuleError("Order must be marked delivered before escrow release")
        payment.held = False
        payment.released = True
        payment.released_at = timezone.now()
        payment.save(update_fields=["held", "released", "released_at", "updated_at"])
        payment.order.transition_to("Completed")
        record_activity(buyer_id, "escrow_released", "payment", payment.id)
        return payment

    @staticmethod
    @transaction.atomic
    def refund_payment(payment_id, buyer_id):
        payment = PaymentService._get_payment_for_buyer(payment_id, buyer_id, lock=True)
        if payment.status not in ("Successful", "Held"):
            raise BusinessRuleError(f"Cannot refund payment in status '{payment.status}'")
        if payment.order.status != "Paid" or Delivery.objects.filter(
            fulfilment__order_id=payment.order_id
        ).exists():
            raise BusinessRuleError("Payment cannot be refunded after a delivery request exists")
        payment.status = "Refunded"
        payment.held = False
        payment.released = False
        payment.save(update_fields=["status", "held", "released", "updated_at"])
        payment.order.transition_to("Cancelled")
        OrderService._restock_order(payment.order)
        record_activity(buyer_id, "payment_refunded", "payment", payment.id)
        return payment

    @staticmethod
    def get_payment(payment_id):
        try:
            return Payment.objects.select_related("order__buyer").get(pk=payment_id)
        except Payment.DoesNotExist:
            return None

    @staticmethod
    def get_payments_by_order(order_id, buyer_id):
        user = AccountService.get_user(buyer_id)
        if user is None or not user.is_active or not user.is_buyer():
            raise BusinessRuleError("Only an active buyer can view payments")
        order = Order.objects.filter(pk=order_id, buyer__user_id=buyer_id).first()
        if order is None:
            raise BusinessRuleError("Buyer is not authorised to view payments for this order")
        return Payment.objects.filter(order=order).order_by("-initiated_at")

    @staticmethod
    def get_successful_payments():
        return Payment.objects.filter(status="Successful")

    @staticmethod
    def get_released_payments():
        return Payment.objects.filter(released=True)
