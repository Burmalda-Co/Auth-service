from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .serializers import (
    AuthResponseSerializer,
    LoginSerializer,
    LogoutSerializer,
    RefreshResponseSerializer,
    RegisterSerializer,
    UserSerializer,
)


@extend_schema(tags=["auth"], summary="Register a new user", responses={201: AuthResponseSerializer})
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema(tags=["auth"], summary="Login: obtain access and refresh tokens", responses={200: AuthResponseSerializer})
class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer


@extend_schema(tags=["auth"], summary="Refresh tokens (refresh token is rotated)", responses={200: RefreshResponseSerializer})
class RefreshView(TokenRefreshView):
    pass


@extend_schema(tags=["auth"], summary="Logout: blacklist the refresh token", request=LogoutSerializer, responses={204: None})
class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
