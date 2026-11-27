"""Transporter views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from core.exceptions import BusinessRuleError
from accounts.permissions import IsTransporter
from .models import TransporterProfile
from .serializers import (
    TransporterProfileSerializer,
    TransporterProfileCreateSerializer,
    TransporterAvailabilitySerializer,
)
from .services import TransporterService
from accounts.serializers import UserSerializer


@api_view(["POST"])
@permission_classes([IsTransporter])
def create_profile(request):
    serializer = TransporterProfileCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        profile = TransporterService.create_profile(
            user_id=request.user.id,
            vehicle_type=serializer.validated_data["vehicle_type"],
            vehicle_capacity_kg=serializer.validated_data["vehicle_capacity_kg"],
            operating_locations=serializer.validated_data.get("operating_locations", ""),
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(TransporterProfileSerializer(profile).data, status=status.HTTP_201_CREATED)


@api_view(["GET", "PATCH"])
@permission_classes([IsTransporter])
def profile(request):
    profile = TransporterService.get_profile(request.user.id)
    if profile is None:
        return Response({"error": "Transporter profile not found"}, status=status.HTTP_404_NOT_FOUND)
    if request.method == "GET":
        return Response(TransporterProfileSerializer(profile).data)
    serializer = TransporterProfileCreateSerializer(data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    try:
        profile = TransporterService.create_profile(
            user_id=request.user.id,
            vehicle_type=serializer.validated_data.get("vehicle_type", profile.vehicle_type),
            vehicle_capacity_kg=serializer.validated_data.get(
                "vehicle_capacity_kg", profile.vehicle_capacity_kg
            ),
            operating_locations=serializer.validated_data.get(
                "operating_locations", profile.operating_locations
            ),
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(TransporterProfileSerializer(profile).data)


@api_view(["PATCH"])
@permission_classes([IsTransporter])
def availability(request):
    profile = TransporterService.get_profile(request.user.id)
    if profile is None:
        return Response({"error": "Transporter profile not found"}, status=status.HTTP_404_NOT_FOUND)
    serializer = TransporterAvailabilitySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        profile = TransporterService.update_availability(
            user_id=request.user.id,
            status=serializer.validated_data["status"],
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(TransporterProfileSerializer(profile).data)


@api_view(["GET"])
@permission_classes([IsTransporter])
def available_transporters(request):
    users = TransporterService.get_available_transporters()
    return Response(UserSerializer(users, many=True).data)
