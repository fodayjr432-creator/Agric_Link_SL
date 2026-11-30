"""Accounts views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from core.exceptions import BusinessRuleError
from .models import User
from .permissions import IsAdministrator, IsFarmer, IsBuyer, IsTransporter
from .serializers import (
    UserRegistrationSerializer,
    UserSerializer,
    UserProfileUpdateSerializer,
)
from .services import AccountService


def _tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    serializer = UserRegistrationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        user = AccountService.register(
            username=serializer.validated_data["username"],
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            role=serializer.validated_data["role"],
            phone=serializer.validated_data["phone"],
            full_name=serializer.validated_data["full_name"],
            district=serializer.validated_data["district"],
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(
        {"user": UserSerializer(user).data, "tokens": _tokens_for_user(user)},
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    username = request.data.get("username")
    password = request.data.get("password")
    if not username or not password:
        return Response(
            {"error": "Username and password are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    user = AccountService.authenticate(username, password)
    if user is None:
        return Response(
            {"error": "Invalid credentials or deactivated account"},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    return Response({"user": UserSerializer(user).data, "tokens": _tokens_for_user(user)})


@api_view(["GET", "PATCH"])
@permission_classes([])
def profile(request):
    user = request.user
    if not user.is_authenticated:
        return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
    if request.method == "GET":
        return Response(UserSerializer(user).data)
    serializer = UserProfileUpdateSerializer(
        data=request.data, context={"request": request}
    )
    serializer.is_valid(raise_exception=True)
    try:
        user = AccountService.update_user(
            user_id=user.id,
            email=serializer.validated_data.get("email"),
            phone=serializer.validated_data.get("phone"),
            full_name=serializer.validated_data.get("full_name"),
            district=serializer.validated_data.get("district"),
        )
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(UserSerializer(user).data)


@api_view(["GET"])
@permission_classes([IsAdministrator])
def user_list(request):
    users = AccountService.get_all_users()
    role = request.query_params.get("role")
    if role:
        users = users.filter(role_ref__role_code__iexact=role)
    return Response(UserSerializer(users, many=True).data)


@api_view(["POST"])
@permission_classes([IsAdministrator])
def deactivate_account(request, user_id):
    actor_id = request.user.id
    try:
        user = AccountService.deactivate_account(user_id, actor_id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(UserSerializer(user).data)
