"""Delivery views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from core.exceptions import BusinessRuleError
from accounts.permissions import IsBuyer, IsTransporter
from .models import Delivery
from .serializers import (
    DeliverySerializer,
    DeliveryCreateSerializer,
    DeliveryAssignSerializer,
)
from .services import DeliveryService


@api_view(["POST"])
@permission_classes([IsBuyer])
def create_delivery_request(request):
    serializer = DeliveryCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        delivery = DeliveryService.create_delivery_request(
            order_id=serializer.validated_data["order_id"],
            pickup_location=serializer.validated_data["pickup_location"],
            destination=serializer.validated_data["destination"],
            estimated_cost=serializer.validated_data["estimated_cost"],
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data, status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([IsTransporter])
def assign_transporter(request, delivery_id):
    serializer = DeliveryAssignSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        delivery = DeliveryService.assign_transporter(
            delivery_id, serializer.validated_data["transporter_id"]
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def schedule_pickup(request, delivery_id):
    try:
        delivery = DeliveryService.schedule_pickup(delivery_id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def mark_collected(request, delivery_id):
    try:
        delivery = DeliveryService.mark_collected(delivery_id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def mark_in_transit(request, delivery_id):
    try:
        delivery = DeliveryService.mark_in_transit(delivery_id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def mark_delivered(request, delivery_id):
    try:
        delivery = DeliveryService.mark_delivered(delivery_id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def mark_failed(request, delivery_id):
    try:
        delivery = DeliveryService.mark_failed(delivery_id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["POST"])
@permission_classes([IsTransporter])
def cancel_delivery(request, delivery_id):
    try:
        delivery = DeliveryService.cancel_delivery(delivery_id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(DeliverySerializer(delivery).data)


@api_view(["GET"])
@permission_classes([IsBuyer, IsTransporter])
def delivery_detail(request, delivery_id):
    delivery = DeliveryService.get_delivery(delivery_id)
    if delivery is None:
        return Response({"error": "Delivery not found"}, status=status.HTTP_404_NOT_FOUND)
    return Response(DeliverySerializer(delivery).data)


@api_view(["GET"])
@permission_classes([IsBuyer])
def deliveries_by_order(request, order_id):
    deliveries = DeliveryService.get_deliveries_by_order(order_id)
    return Response(DeliverySerializer(deliveries, many=True).data)


@api_view(["GET"])
@permission_classes([IsTransporter])
def deliveries_by_transporter(request, transporter_id):
    deliveries = DeliveryService.get_deliveries_by_transporter(transporter_id)
    return Response(DeliverySerializer(deliveries, many=True).data)


@api_view(["GET"])
@permission_classes([IsTransporter])
def pending_assignment(request):
    deliveries = DeliveryService.get_pending_assignment()
    return Response(DeliverySerializer(deliveries, many=True).data)
