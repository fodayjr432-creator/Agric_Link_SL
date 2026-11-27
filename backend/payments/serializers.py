"""Payment serializers."""
from rest_framework import serializers

from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    order_id = serializers.UUIDField(source="order.id", read_only=True)
    order_reference = serializers.CharField(source="order.order_reference", read_only=True)

    class Meta:
        model = Payment
        fields = (
            "id", "payment_reference", "order_id", "order_reference",
            "amount", "method", "status", "held", "released",
            "confirmed_at", "released_at", "created_at", "updated_at",
        )
        read_only_fields = fields


class PaymentInitiateSerializer(serializers.Serializer):
    order_id = serializers.UUIDField(required=True)
    amount = serializers.DecimalField(required=True, max_digits=12, decimal_places=2, min_value=0)
    method = serializers.CharField(required=True, max_length=100)


class PaymentSimulateSerializer(serializers.Serializer):
    success = serializers.BooleanField(required=False, default=True)


class PaymentReleaseSerializer(serializers.Serializer):
    delivery_confirmed = serializers.BooleanField(required=False, default=False)
