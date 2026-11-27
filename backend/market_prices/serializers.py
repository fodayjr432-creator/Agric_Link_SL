"""Market price serializers."""
from rest_framework import serializers

from .models import MarketPrice


class MarketPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = MarketPrice
        fields = (
            "id", "product_name", "location", "price_per_unit",
            "observation_date", "created_at",
        )


class MarketPriceRecordSerializer(serializers.Serializer):
    product_name = serializers.CharField(required=True, max_length=255)
    location = serializers.CharField(required=True, max_length=255)
    price_per_unit = serializers.DecimalField(required=True, max_digits=12, decimal_places=2, min_value=0)
    observation_date = serializers.DateTimeField(required=False)
