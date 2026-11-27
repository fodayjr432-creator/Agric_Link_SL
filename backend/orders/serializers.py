"""Order serializers."""
from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    listing_id = serializers.UUIDField(source="listing.id", read_only=True)
    listing_name = serializers.CharField(source="listing.product_name", read_only=True)
    farmer_id = serializers.UUIDField(source="farmer.user.id", read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = (
            "id", "listing_id", "listing_name", "farmer_id",
            "quantity", "unit_price", "subtotal",
        )
        read_only_fields = fields

    def get_subtotal(self, obj):
        return str(obj.subtotal)


class OrderSerializer(serializers.ModelSerializer):
    buyer_id = serializers.UUIDField(source="buyer.user.id", read_only=True)
    buyer_username = serializers.CharField(source="buyer.user.username", read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            "id", "order_reference", "buyer_id", "buyer_username", "status",
            "subtotal", "total_value", "items", "created_at", "updated_at",
        )
        read_only_fields = fields


class OrderCreateSerializer(serializers.Serializer):
    items = serializers.ListField(
        child=serializers.DictField(), required=True, allow_empty=False
    )


class OrderStatusTransitionSerializer(serializers.Serializer):
    new_status = serializers.ChoiceField(
        choices=[(s, s) for s in (
            "Pending", "Accepted", "Rejected", "Payment Pending", "Paid",
            "Processing", "Ready for Collection", "In Transit", "Delivered",
            "Completed", "Cancelled", "Disputed",
        )]
    )
