"""Farmer views (profile management only)."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from core.exceptions import BusinessRuleError
from accounts.permissions import IsFarmer
from .models import FarmerProfile
from .serializers import (
    FarmerProfileSerializer,
    FarmerProfileCreateSerializer,
)
from .services import FarmerService


@api_view(["POST"])
@permission_classes([IsFarmer])
def create_profile(request):
    serializer = FarmerProfileCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        profile = FarmerService.create_profile(
            user_id=request.user.id,
            farm_location=serializer.validated_data["farm_location"],
            farm_size_hectares=serializer.validated_data.get("farm_size_hectares"),
            community=serializer.validated_data.get("community"),
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(FarmerProfileSerializer(profile).data, status=status.HTTP_201_CREATED)


@api_view(["GET", "PATCH"])
@permission_classes([IsFarmer])
def profile(request):
    profile = FarmerService.get_profile(request.user.id)
    if profile is None:
        return Response({"error": "Farmer profile not found"}, status=status.HTTP_404_NOT_FOUND)
    if request.method == "GET":
        return Response(FarmerProfileSerializer(profile).data)
    serializer = FarmerProfileCreateSerializer(data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    try:
        profile = FarmerService.update_profile(
            user_id=request.user.id,
            farm_location=serializer.validated_data.get("farm_location"),
            farm_size_hectares=serializer.validated_data.get("farm_size_hectares"),
            community=serializer.validated_data.get("community"),
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(FarmerProfileSerializer(profile).data)
