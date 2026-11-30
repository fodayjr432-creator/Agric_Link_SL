"""Delivery serializers."""
from rest_framework import serializers

from .models import Delivery


class DeliverySerializer(serializers.ModelSerializer):
    # Deliveries link to an order_fulfilment; expose the parent order for API
    # compatibility (the previous contract returned order_id/order_reference).
    order_id = serializers.UUIDField(source="fulfilment.order.id", read_only=True)
    order_reference = serializers.CharField(
        source="fulfilment.order.order_reference", read_only=True
    )
    fulfilment_id = serializers.UUIDField(source="fulfilment.id", read_only=True)
    transporter_id = serializers.UUIDField(source="transporter.user.id", read_only=True)

    class Meta:
        model = Delivery
        fields = (
            "id", "delivery_reference", "order_id", "order_reference",
            "fulfilment_id", "transporter_id", "pickup_location", "destination",
            "status", "estimated_cost", "confirmed_at", "created_at", "updated_at",
        )
        read_only_fields = fields


class DeliveryCreateSerializer(serializers.Serializer):
    order_id = serializers.UUIDField(required=True)
    pickup_location = serializers.CharField(required=True, max_length=255)
    destination = serializers.CharField(required=True, max_length=255)
    estimated_cost = serializers.DecimalField(required=True, max_digits=14, decimal_places=2, min_value=0)


class DeliveryAssignSerializer(serializers.Serializer):
    transporter_id = serializers.UUIDField(required=True)