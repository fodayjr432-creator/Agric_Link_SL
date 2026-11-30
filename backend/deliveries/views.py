"""Delivery views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from core.exceptions import BusinessRuleError
from accounts.permissions import (
    IsAdministrator,
    IsBuyer,
    IsBuyerOrTransporterOrAdmin,
    IsTransporter,
)
from orders.models import Order
from .models import Delivery
from .serializers import (
    DeliverySerializer,
    DeliveryCreateSerializer,
    DeliveryAssignSerializer,
)
from .services import DeliveryService


def _delivery_for_transporter(request, delivery_id):
    delivery = DeliveryService.get_delivery(delivery_id)
    if delivery is None or not delivery.transporter_id:
        return None, Response({"error": "Delivery not found"}, status=status.HTTP_404_NOT_FOUND)
    if delivery.transporter.user_id != request.user.id:
        return None, Response({"error": "Delivery not found"}, status=status.HTTP_404_NOT_FOUND)
    return delivery, None


@api_view(["POST"])
@permission_classes([IsBuyer])
def create_delivery_request(request):
    serializer = DeliveryCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    if not Order.objects.filter(
        pk=serializer.validated_data["order_id"], buyer__user_id=request.user.id
    ).exists():
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
    try:
        delivery = DeliveryService.create_delivery_request(
            order_id=serializer.validated_data["order_id"],
            pickup_location=serializer.validated_data["pickup_location"],
            destination=serializer.validated_data["destination"],
            estimated_cost=serializer.validated_data["estimated_cost"],
            buyer_id=request.user.id,
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(
        DeliverySerializer(delivery, many=True).data, status=status.HTTP_201_CREATED
    )


@api_view(["POST"])
@permission_classes([IsAdministrator])
def assign_transporter(request, delivery_id):
    serializer = DeliveryAssignSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        delivery = DeliveryService.assign_transporter(
            delivery_id, serializer.validated_data["transporter_id"],
            dispatcher_id=request.user.id,
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def schedule_pickup(request, delivery_id):
    _, error = _delivery_for_transporter(request, delivery_id)
    if error:
        return error
    try:
        delivery = DeliveryService.schedule_pickup(delivery_id, actor_id=request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def mark_collected(request, delivery_id):
    _, error = _delivery_for_transporter(request, delivery_id)
    if error:
        return error
    try:
        delivery = DeliveryService.mark_collected(delivery_id, actor_id=request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def mark_in_transit(request, delivery_id):
    _, error = _delivery_for_transporter(request, delivery_id)
    if error:
        return error
    try:
        delivery = DeliveryService.mark_in_transit(delivery_id, actor_id=request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def mark_delivered(request, delivery_id):
    _, error = _delivery_for_transporter(request, delivery_id)
    if error:
        return error
    try:
        delivery = DeliveryService.mark_delivered(delivery_id, actor_id=request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def mark_failed(request, delivery_id):
    _, error = _delivery_for_transporter(request, delivery_id)
    if error:
        return error
    try:
        delivery = DeliveryService.mark_failed(delivery_id, actor_id=request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def cancel_delivery(request, delivery_id):
    _, error = _delivery_for_transporter(request, delivery_id)
    if error:
        return error
    try:
        delivery = DeliveryService.cancel_delivery(delivery_id, actor_id=request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsBuyer])
def confirm_delivery(request, delivery_id):
    if not Delivery.objects.filter(
        pk=delivery_id, fulfilment__order__buyer__user_id=request.user.id
    ).exists():
        return Response({"error": "Delivery not found"}, status=status.HTTP_404_NOT_FOUND)
    try:
        delivery = DeliveryService.confirm_delivery(delivery_id, buyer_id=request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["GET"])
@permission_classes([IsBuyerOrTransporterOrAdmin])
def delivery_detail(request, delivery_id):
    delivery = DeliveryService.get_delivery(delivery_id)
    if delivery is None:
        return Response({"error": "Delivery not found"}, status=status.HTTP_404_NOT_FOUND)
    user = request.user
    is_buyer = delivery.fulfilment.order.buyer.user_id == user.id
    is_assigned_transporter = (
        delivery.transporter_id and delivery.transporter.user_id == user.id
    )
    if not (user.is_admin() or is_buyer or is_assigned_transporter):
        return Response({"error": "Delivery not found"}, status=status.HTTP_404_NOT_FOUND)
    return Response(DeliverySerializer(delivery).data)


@api_view(["GET"])
@permission_classes([IsBuyer])
def deliveries_by_order(request, order_id):
    if not Order.objects.filter(pk=order_id, buyer__user_id=request.user.id).exists():
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
    deliveries = DeliveryService.get_deliveries_by_order(order_id)
    return Response(DeliverySerializer(deliveries, many=True).data)


@api_view(["GET"])
@permission_classes([IsTransporter])
def deliveries_by_transporter(request, transporter_id):
    if str(transporter_id) != str(request.user.id):
        return Response({"error": "Delivery not found"}, status=status.HTTP_404_NOT_FOUND)
    deliveries = DeliveryService.get_deliveries_by_transporter(request.user.id)
    return Response(DeliverySerializer(deliveries, many=True).data)


@api_view(["GET"])
@permission_classes([IsTransporter])
def pending_assignment(request):
    deliveries = DeliveryService.get_pending_assignment()
    return Response(DeliverySerializer(deliveries, many=True).data)
