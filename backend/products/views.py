"""Product listing views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from core.exceptions import BusinessRuleError
from accounts.permissions import IsFarmer
from .models import ProductListing
from .serializers import (
    ProductListingSerializer,
    ProductListingCreateSerializer,
)
from .services import ListingService


@api_view(["POST"])
@permission_classes([IsFarmer])
def create_listing(request):
    serializer = ProductListingCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        listing = ListingService.create_listing(
            user_id=request.user.id,
            product_name=serializer.validated_data["product_name"],
            category=serializer.validated_data["category"],
            quantity_available=serializer.validated_data["quantity_available"],
            unit=serializer.validated_data["unit"],
            price_per_unit=serializer.validated_data["price_per_unit"],
            description=serializer.validated_data["description"],
            collection_location=serializer.validated_data["collection_location"],
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(ProductListingSerializer(listing).data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
@permission_classes([AllowAny])
def list_listings(request):
    listings = ListingService.get_available()
    search = request.query_params.get("search")
    category = request.query_params.get("category")
    location = request.query_params.get("location")
    max_price = request.query_params.get("max_price")
    if search:
        listings = ListingService.search_by_name(search)
    if category:
        listings = ListingService.filter_by_category(category)
    if location:
        listings = ListingService.filter_by_location(location)
    if max_price is not None:
        try:
            listings = ListingService.filter_by_price(max_price)
        except ValueError:
            return Response(
                {"error": "max_price must be a non-negative number"},
                status=status.HTTP_400_BAD_REQUEST,
            )
    return Response(ProductListingSerializer(listings, many=True).data)


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsFarmer])
def listing_detail(request, listing_id):
    listing = ListingService.get_listing(listing_id)
    if listing is None:
        return Response({"error": "Listing not found"}, status=status.HTTP_404_NOT_FOUND)
    if request.method == "GET":
        return Response(ProductListingSerializer(listing).data)
    if request.method == "PATCH":
        serializer = ProductListingCreateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            listing = ListingService.update_listing(
                listing_id, request.user.id, **serializer.validated_data
            )
        except BusinessRuleError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ProductListingSerializer(listing).data)
    try:
        ListingService.deactivate_listing(listing_id, request.user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
@permission_classes([IsFarmer])
def my_listings(request):
    listings = ListingService.get_listings_by_farmer(request.user.id)
    return Response(ProductListingSerializer(listings, many=True).data)
