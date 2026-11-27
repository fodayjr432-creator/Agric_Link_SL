"""Transporter serializers."""
from rest_framework import serializers

from .models import TransporterProfile


class TransporterProfileSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(source="user.id", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = TransporterProfile
        fields = (
            "id", "user_id", "username", "vehicle_type",
            "vehicle_capacity_kg", "operating_locations",
            "availability_status", "created_at", "updated_at",
        )


class TransporterProfileCreateSerializer(serializers.Serializer):
    vehicle_type = serializers.CharField(required=True, max_length=100)
    vehicle_capacity_kg = serializers.DecimalField(
        required=True, max_digits=12, decimal_places=2, min_value=0
    )
    operating_locations = serializers.CharField(required=False, allow_blank=True, max_length=255)


class TransporterAvailabilitySerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[("available", "available"), ("unavailable", "unavailable"), ("busy", "busy")]
    )
