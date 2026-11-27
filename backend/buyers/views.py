"""Buyer views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from core.exceptions import BusinessRuleError
from accounts.permissions import IsBuyer
from .models import BuyerProfile
from .serializers import (
    BuyerProfileSerializer,
    BuyerProfileCreateSerializer,
    OrderSerializer,
)
from .services import BuyerService


@api_view(["POST"])
@permission_classes([IsBuyer])
def create_profile(request):
    serializer = BuyerProfileCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        profile = BuyerService.create_profile(
            user_id=request.user.id,
            buyer_type=serializer.validated_data.get("buyer_type", "individual"),
            business_name=serializer.validated_data.get("business_name"),
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(BuyerProfileSerializer(profile).data, status=status.HTTP_201_CREATED)


@api_view(["GET", "PATCH"])
@permission_classes([IsBuyer])
def profile(request):
    profile = BuyerService.get_profile(request.user.id)
    if profile is None:
        return Response({"error": "Buyer profile not found"}, status=status.HTTP_404_NOT_FOUND)
    if request.method == "GET":
        return Response(BuyerProfileSerializer(profile).data)
    serializer = BuyerProfileCreateSerializer(data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    try:
        profile = BuyerService.update_profile(
            user_id=request.user.id,
            buyer_type=serializer.validated_data.get("buyer_type"),
            business_name=serializer.validated_data.get("business_name"),
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(BuyerProfileSerializer(profile).data)


@api_view(["GET"])
@permission_classes([IsBuyer])
def order_history(request):
    orders = BuyerService.get_order_history(request.user.id)
    return Response(OrderSerializer(orders, many=True).data)


@api_view(["GET"])
@permission_classes([IsBuyer])
def search_buyers(request):
    query = request.query_params.get("q", "")
    results = BuyerService.search_buyers(query)
    from accounts.serializers import UserSerializer
    return Response(UserSerializer(results, many=True).data)
