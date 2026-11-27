"""Payment views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from core.exceptions import BusinessRuleError
from accounts.permissions import IsBuyer
from .models import Payment
from .serializers import (
    PaymentSerializer,
    PaymentInitiateSerializer,
    PaymentSimulateSerializer,
    PaymentReleaseSerializer,
)
from .services import PaymentService


@api_view(["POST"])
@permission_classes([IsBuyer])
def initiate_payment(request):
    serializer = PaymentInitiateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        payment = PaymentService.initiate_payment(
            order_id=serializer.validated_data["order_id"],
            amount=serializer.validated_data["amount"],
            method=serializer.validated_data["method"],
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([IsBuyer])
def simulate_payment(request, payment_id):
    serializer = PaymentSimulateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        payment = PaymentService.simulate_payment_provider(
            payment_id, success=serializer.validated_data.get("success", True)
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)


@api_view(["POST"])
@permission_classes([IsBuyer])
def hold_escrow(request, payment_id):
    try:
        payment = PaymentService.hold_payment_escrow(payment_id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)


@api_view(["POST"])
@permission_classes([IsBuyer])
def release_escrow(request, payment_id):
    serializer = PaymentReleaseSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        payment = PaymentService.release_escrow(
            payment_id,
            delivery_confirmed=serializer.validated_data.get("delivery_confirmed", False),
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)


@api_view(["POST"])
@permission_classes([IsBuyer])
def refund_payment(request, payment_id):
    try:
        payment = PaymentService.refund_payment(payment_id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)


@api_view(["GET"])
@permission_classes([IsBuyer])
def payment_detail(request, payment_id):
    payment = PaymentService.get_payment(payment_id)
    if payment is None:
        return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)
    return Response(PaymentSerializer(payment).data)


@api_view(["GET"])
@permission_classes([IsBuyer])
def payments_by_order(request, order_id):
    payments = PaymentService.get_payments_by_order(order_id)
    return Response(PaymentSerializer(payments, many=True).data)
