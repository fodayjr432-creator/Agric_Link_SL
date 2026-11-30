"""Buyer serializers."""
from rest_framework import serializers

from .models import BuyerProfile
from orders.models import Order


class BuyerProfileSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(source="user.id", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)
    buyer_type = serializers.SerializerMethodField()
    is_business = serializers.BooleanField(read_only=True)

    class Meta:
        model = BuyerProfile
        fields = (
            "user_id", "username", "buyer_type", "is_business",
            "business_name", "created_at", "updated_at",
        )

    def get_buyer_type(self, obj):
        # Expose the stable app-level value ("individual"/"business") while the
        # DB stores the mapped value (business -> retailer). See design doc R1.
        return "business" if obj.is_business else "individual"


class BuyerProfileCreateSerializer(serializers.Serializer):
    buyer_type = serializers.ChoiceField(
        choices=[("individual", "individual"), ("business", "business")],
        default="individual",
    )
    business_name = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, max_length=180
    )


class OrderSerializer(serializers.ModelSerializer):
    buyer_id = serializers.UUIDField(source="buyer.user.id", read_only=True)

    class Meta:
        model = Order
        fields = (
            "id", "order_reference", "buyer_id", "status",
            "subtotal", "total_value", "placed_at", "updated_at",
        )
        read_only_fields = fields