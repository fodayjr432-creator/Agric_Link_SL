"""Order views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from core.exceptions import BusinessRuleError
from accounts.permissions import IsBuyer, IsFarmer
from .models import Order
from .serializers import (
    OrderSerializer,
    OrderCreateSerializer,
    OrderStatusTransitionSerializer,
)
from .services import OrderService


@api_view(["POST"])
@permission_classes([IsBuyer])
def create_order(request):
    serializer = OrderCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        order = OrderService.create_order(
            buyer_id=request.user.id, items=serializer.validated_data["items"]
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
@permission_classes([IsBuyer])
def my_orders(request):
    orders = OrderService.get_orders_by_buyer(request.user.id)
    return Response(OrderSerializer(orders, many=True).data)


@api_view(["GET"])
@permission_classes([IsFarmer])
def farmer_orders(request):
    orders = OrderService.get_orders_by_farmer(request.user.id)
    return Response(OrderSerializer(orders, many=True).data)


@api_view(["GET"])
@permission_classes([IsBuyer, IsFarmer])
def order_detail(request, order_id):
    order = OrderService.get_order(order_id)
    if order is None:
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
    return Response(OrderSerializer(order).data)


@api_view(["POST"])
@permission_classes([IsFarmer])
def accept_order_item(request, order_id, item_id):
    try:
        order = OrderService.accept_order_item(
            order_id, item_id, request.user.id
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(OrderSerializer(order).data)


@api_view(["POST"])
@permission_classes([IsFarmer])
def reject_order_item(request, order_id, item_id):
    try:
        order = OrderService.reject_order_item(
            order_id, item_id, request.user.id
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(OrderSerializer(order).data)


@api_view(["POST"])
@permission_classes([IsBuyer])
def cancel_order(request, order_id):
    try:
        order = OrderService.cancel_order(order_id, request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(OrderSerializer(order).data)


@api_view(["POST"])
@permission_classes([IsBuyer, IsFarmer])
def transition_order_status(request, order_id):
    serializer = OrderStatusTransitionSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        order = OrderService.transition_order_status(
            order_id, serializer.validated_data["new_status"]
        )
    except (BusinessRuleError, ValueError) as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(OrderSerializer(order).data)


@api_view(["GET"])
@permission_classes([IsBuyer, IsFarmer])
def all_orders(request):
    orders = OrderService.get_all_orders()
    return Response(OrderSerializer(orders, many=True).data)
