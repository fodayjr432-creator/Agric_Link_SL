"""Product listing serializers."""
from rest_framework import serializers
from decimal import Decimal

from .models import ProductListing


class ProductListingSerializer(serializers.ModelSerializer):
    farmer_id = serializers.UUIDField(source="farmer.user.id", read_only=True)
    farmer_username = serializers.CharField(source="farmer.user.username", read_only=True)
    category = serializers.CharField(source="category.category_name", read_only=True)
    is_available = serializers.BooleanField(read_only=True)

    class Meta:
        model = ProductListing
        fields = (
            "id", "farmer_id", "farmer_username", "product_name", "category",
            "quantity_available", "unit", "price_per_unit", "description",
            "collection_location", "is_active", "is_available",
            "created_at", "updated_at",
        )
        read_only_fields = ("id", "farmer", "created_at", "updated_at")


class ProductListingCreateSerializer(serializers.Serializer):
    product_name = serializers.CharField(required=True, max_length=150)
    category = serializers.ChoiceField(
        choices=[(c, c) for c in ("Grains", "Tubers", "Vegetables", "Fruits",
                                  "Legumes", "Livestock", "Poultry", "Fish",
                                  "Oil Palm", "Cocoa", "Coffee", "Other")]
    )
    quantity_available = serializers.DecimalField(
        required=True, max_digits=14, decimal_places=3, min_value=0
    )
    unit = serializers.ChoiceField(
        choices=[(u, u) for u in ("bags", "kilograms", "tonnes", "crates")]
    )
    price_per_unit = serializers.DecimalField(
        required=True, max_digits=14, decimal_places=2, min_value=Decimal("0.01")
    )
    description = serializers.CharField(required=True, allow_blank=False)
    collection_location = serializers.CharField(required=True, max_length=255)
