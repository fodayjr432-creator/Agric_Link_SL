"""Buyer serializers."""
from rest_framework import serializers

from .models import BuyerProfile
from orders.models import Order


class BuyerProfileSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(source="user.id", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = BuyerProfile
        fields = (
            "id", "user_id", "username", "buyer_type",
            "business_name", "created_at", "updated_at",
        )


class BuyerProfileCreateSerializer(serializers.Serializer):
    buyer_type = serializers.ChoiceField(
        choices=[("individual", "individual"), ("business", "business")],
        default="individual",
    )
    business_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)


class OrderSerializer(serializers.ModelSerializer):
    buyer_id = serializers.UUIDField(source="buyer.user.id", read_only=True)

    class Meta:
        model = Order
        fields = (
            "id", "order_reference", "buyer_id", "status",
            "subtotal", "total_value", "created_at", "updated_at",
        )
        read_only_fields = fields
