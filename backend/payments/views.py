"""Payment views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from core.exceptions import BusinessRuleError
from accounts.permissions import IsBuyer
from orders.models import Order
from .models import Payment
from .serializers import (
    PaymentSerializer,
    PaymentInitiateSerializer,
    PaymentSimulateSerializer,
)
from .services import PaymentService


def _payment_for_buyer(request, payment_id):
    payment = PaymentService.get_payment(payment_id)
    if payment is None or payment.order.buyer.user_id != request.user.id:
        return None, Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)
    return payment, None


@api_view(["POST"])
@permission_classes([IsBuyer])
def initiate_payment(request):
    serializer = PaymentInitiateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    if not Order.objects.filter(
        pk=serializer.validated_data["order_id"], buyer__user_id=request.user.id
    ).exists():
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
    try:
        payment = PaymentService.initiate_payment(
            order_id=serializer.validated_data["order_id"],
            amount=serializer.validated_data["amount"],
            method=serializer.validated_data["method"],
            buyer_id=request.user.id,
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([IsBuyer])
def simulate_payment(request, payment_id):
    _, error = _payment_for_buyer(request, payment_id)
    if error:
        return error
    serializer = PaymentSimulateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        payment = PaymentService.simulate_payment_provider(
            payment_id, buyer_id=request.user.id,
            success=serializer.validated_data.get("success", True)
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)


@api_view(["POST"])
@permission_classes([IsBuyer])
def hold_escrow(request, payment_id):
    _, error = _payment_for_buyer(request, payment_id)
    if error:
        return error
    try:
        payment = PaymentService.hold_payment_escrow(payment_id, buyer_id=request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)


@api_view(["POST"])
@permission_classes([IsBuyer])
def release_escrow(request, payment_id):
    _, error = _payment_for_buyer(request, payment_id)
    if error:
        return error
    try:
        payment = PaymentService.release_escrow(payment_id, buyer_id=request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)


@api_view(["POST"])
@permission_classes([IsBuyer])
def refund_payment(request, payment_id):
    _, error = _payment_for_buyer(request, payment_id)
    if error:
        return error
    try:
        payment = PaymentService.refund_payment(payment_id, buyer_id=request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)


@api_view(["GET"])
@permission_classes([IsBuyer])
def payment_detail(request, payment_id):
    payment, error = _payment_for_buyer(request, payment_id)
    if error:
        return error
    return Response(PaymentSerializer(payment).data)


@api_view(["GET"])
@permission_classes([IsBuyer])
def payments_by_order(request, order_id):
    if not Order.objects.filter(pk=order_id, buyer__user_id=request.user.id).exists():
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
    payments = PaymentService.get_payments_by_order(order_id, buyer_id=request.user.id)
    return Response(PaymentSerializer(payments, many=True).data)
