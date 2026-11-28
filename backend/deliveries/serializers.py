"""Delivery serializers."""
from rest_framework import serializers

from .models import Delivery


class DeliverySerializer(serializers.ModelSerializer):
    order_id = serializers.UUIDField(source="order.id", read_only=True)
    order_reference = serializers.CharField(source="order.order_reference", read_only=True)
    transporter_id = serializers.UUIDField(source="transporter.user.id", read_only=True)

    class Meta:
        model = Delivery
        fields = (
            "id", "delivery_reference", "order_id", "order_reference",
            "transporter_id", "pickup_location", "destination", "status",
            "estimated_cost", "confirmed_at", "buyer_confirmed_at",
            "created_at", "updated_at",
        )
        read_only_fields = fields


class DeliveryCreateSerializer(serializers.Serializer):
    order_id = serializers.UUIDField(required=True)
    pickup_location = serializers.CharField(required=True, max_length=255)
    destination = serializers.CharField(required=True, max_length=255)
    estimated_cost = serializers.DecimalField(required=True, max_digits=12, decimal_places=2, min_value=0)


class DeliveryAssignSerializer(serializers.Serializer):
    transporter_id = serializers.UUIDField(required=True)
