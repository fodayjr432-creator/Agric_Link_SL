"""Payment management service: simulated payments and escrow."""

from typing import Optional, List
from config import generate_id, PAYMENT_STATUSES_WITH_ESCROW
from models.payment import Payment
from repositories.payment_repository import PaymentRepository
from repositories.order_repository import OrderRepository
from validation.business_rules import BusinessRules, BusinessRuleError
from validation.validators import require_positive_number, require_non_empty, ValidationError


class PaymentService:
    def __init__(
        self,
        payment_repo: PaymentRepository,
        order_repo: OrderRepository,
        rules: BusinessRules,
    ):
        self.payment_repo = payment_repo
        self.order_repo = order_repo
        self.rules = rules

    def initiate_payment(
        self,
        order_id: str,
        amount: float,
        method: str,
    ) -> Payment:
        order = self.rules.validate_payment_order(order_id)
        self.rules.prevent_duplicate_payment(order_id)
        amount = require_positive_number(amount, "amount")
        method = require_non_empty(method, "method")

        # Verify amount matches order total
        if abs(amount - order.total_value) > 0.001:
            raise BusinessRuleError(
                f"Payment amount {amount} does not match order total {order.total_value}"
            )

        payment = Payment(
            id=generate_id("pay_"),
            payment_reference=generate_id("PAY-"),
            order_id=order_id,
            amount=amount,
            method=method,
            status="Pending",
        )
        self.payment_repo.add(payment)
        return payment

    def simulate_payment_provider(
        self,
        payment_id: str,
        success: bool = True,
    ) -> Payment:
        payment = self.payment_repo.get(payment_id)
        if payment is None:
            raise BusinessRuleError(f"Payment {payment_id} does not exist")
        if payment.status != "Pending":
            raise BusinessRuleError(f"Payment {payment_id} is already processed")

        if success:
            payment.status = "Successful"
            from datetime import datetime, timezone
            payment.confirmed_at = datetime.now(timezone.utc).isoformat()
        else:
            payment.status = "Failed"
        payment.touch()
        self.payment_repo.update(payment)
        return payment

    def hold_payment_escrow(self, payment_id: str) -> Payment:
        payment = self.payment_repo.get(payment_id)
        if payment is None:
            raise BusinessRuleError(f"Payment {payment_id} does not exist")
        payment.mark_held()
        self.payment_repo.update(payment)
        return payment

    def release_escrow(self, payment_id: str, delivery_confirmed: bool = False) -> Payment:
        payment = self.payment_repo.get(payment_id)
        if payment is None:
            raise BusinessRuleError(f"Payment {payment_id} does not exist")
        if not delivery_confirmed:
            raise BusinessRuleError(
                "Escrow release requires delivery confirmation (rule 16)"
            )
        payment.mark_released()
        self.payment_repo.update(payment)
        return payment

    def refund_payment(self, payment_id: str) -> Payment:
        payment = self.payment_repo.get(payment_id)
        if payment is None:
            raise BusinessRuleError(f"Payment {payment_id} does not exist")
        if payment.status not in ("Successful", "Held"):
            raise BusinessRuleError(
                f"Cannot refund payment in status '{payment.status}'"
            )
        payment.status = "Refunded"
        payment.held = False
        payment.released = False
        payment.touch()
        self.payment_repo.update(payment)
        return payment

    def get_payment(self, payment_id: str) -> Optional[Payment]:
        return self.payment_repo.get(payment_id)

    def get_payments_by_order(self, order_id: str) -> List[Payment]:
        return self.payment_repo.get_by_order(order_id)

    def get_successful_payments(self) -> List[Payment]:
        return [p for p in self.payment_repo.get_all() if p.status == "Successful"]

    def get_released_payments(self) -> List[Payment]:
        return [p for p in self.payment_repo.get_all() if p.released]
