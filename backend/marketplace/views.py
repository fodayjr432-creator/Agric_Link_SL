"""Marketplace views (browse, search, filter produce listings)."""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from products.services import ListingService
from products.serializers import ProductListingSerializer


@api_view(["GET"])
@permission_classes([AllowAny])
def marketplace_listings(request):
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
                status=400,
            )
    return Response(ProductListingSerializer(listings, many=True).data)


@api_view(["GET"])
@permission_classes([AllowAny])
def marketplace_listing_detail(request, listing_id):
    from products.services import ListingService as LS
    listing = LS.get_listing(listing_id)
    if listing is None:
        return Response({"error": "Listing not found"}, status=404)
    data = ProductListingSerializer(listing).data
    # Only expose marketplace contact details; do not serialize account PII.
    try:
        from farmers.models import FarmerProfile
        profile = FarmerProfile.objects.get(pk=listing.farmer_id)
        data["farmer"] = {
            "username": profile.user.username,
            "full_name": profile.user.full_name,
            "district": profile.user.district,
        }
    except Exception:
        data["farmer"] = None
    return Response(data)
