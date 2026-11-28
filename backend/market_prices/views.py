"""Market price views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from accounts.permissions import IsFarmerOrAdmin
from core.exceptions import BusinessRuleError

from .models import MarketPrice
from .serializers import (
    MarketPriceSerializer,
    MarketPriceRecordSerializer,
)
from .services import MarketPriceService


@api_view(["POST"])
@permission_classes([IsFarmerOrAdmin])
def record_price(request):
    serializer = MarketPriceRecordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        price = MarketPriceService.record_price(
            product_name=serializer.validated_data["product_name"],
            location=serializer.validated_data["location"],
            price_per_unit=serializer.validated_data["price_per_unit"],
            observation_date=serializer.validated_data.get("observation_date"),
            actor_id=request.user.id,
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(MarketPriceSerializer(price).data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
@permission_classes([])
def list_prices(request):
    prices = MarketPriceService.get_current_prices()
    return Response(MarketPriceSerializer(prices, many=True).data)


@api_view(["GET"])
@permission_classes([])
def prices_by_product(request, product_name):
    prices = MarketPriceService.get_prices_by_product(product_name)
    return Response(MarketPriceSerializer(prices, many=True).data)


@api_view(["GET"])
@permission_classes([])
def prices_by_location(request, location):
    prices = MarketPriceService.get_prices_by_location(location)
    return Response(MarketPriceSerializer(prices, many=True).data)


@api_view(["GET"])
@permission_classes([])
def compare_prices(request, product_name):
    return Response(MarketPriceService.compare_prices(product_name))


@api_view(["GET"])
@permission_classes([])
def average_price(request, product_name):
    avg = MarketPriceService.calculate_average_price(product_name)
    return Response({"product": product_name, "average": str(avg) if avg is not None else None})
