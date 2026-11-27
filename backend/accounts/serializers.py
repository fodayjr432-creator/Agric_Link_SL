"""Accounts serializers."""
from rest_framework import serializers

from .models import User


class UserRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(required=True, max_length=150)
    email = serializers.EmailField(required=True, max_length=254)
    password = serializers.CharField(required=True, write_only=True, min_length=6)
    role = serializers.ChoiceField(
        choices=User.ROLE_CHOICES if hasattr(User, "ROLE_CHOICES")
        else [(r, r) for r in ("farmer", "buyer", "transporter", "administrator")],
        required=True,
    )
    phone = serializers.CharField(required=True, max_length=30)
    full_name = serializers.CharField(required=True, max_length=255)
    district = serializers.CharField(required=True, max_length=100)

    def validate_username(self, value):
        value = value.strip()
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError(f"Username '{value}' is already taken")
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError(f"Email '{value}' is already registered")
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            role=validated_data["role"],
            phone=validated_data["phone"],
            full_name=validated_data["full_name"],
            district=validated_data["district"],
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id", "username", "email", "role", "phone",
            "full_name", "district", "is_active", "created_at", "updated_at",
        )
        read_only_fields = ("id", "username", "role", "is_active", "created_at", "updated_at")


class UserProfileUpdateSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False, max_length=254)
    phone = serializers.CharField(required=False, max_length=30)
    full_name = serializers.CharField(required=False, max_length=255)
    district = serializers.CharField(required=False, max_length=100)

    def validate_email(self, value):
        value = value.strip().lower()
        if (
            User.objects.filter(email=value)
            .exclude(pk=self.context["request"].user.pk)
            .exists()
        ):
            raise serializers.ValidationError(f"Email '{value}' is already registered")
        return value
