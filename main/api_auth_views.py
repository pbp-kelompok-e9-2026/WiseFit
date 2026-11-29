from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.authtoken.models import Token
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from WiseFit.api import AuthRateThrottle

from .api_serializers import LoginSerializer, RegisterSerializer, UserSerializer

TAGS = ["Auth"]

TokenResponse = inline_serializer("TokenResponse", {"token": serializers.CharField(), "user": UserSerializer()})


def token_payload(user):
    token, _ = Token.objects.get_or_create(user=user)
    return {"token": token.key, "user": UserSerializer(user).data}


class RegisterView(GenericAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [AuthRateThrottle]
    serializer_class = RegisterSerializer

    @extend_schema(tags=TAGS, summary="Daftar akun baru", responses={201: TokenResponse})
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(token_payload(user), status=status.HTTP_201_CREATED)


class LoginView(GenericAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [AuthRateThrottle]
    serializer_class = LoginSerializer

    def get_authenticate_header(self, request):
        return "Token"

    @extend_schema(tags=TAGS, summary="Login, mendapat token", responses={200: TokenResponse})
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(token_payload(serializer.validated_data["user"]))


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=TAGS, summary="Logout, token dihapus", request=None,
                   responses={204: OpenApiResponse(description="Token dihapus")})
    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=TAGS, summary="Profil dan peran user yang sedang login", responses=UserSerializer)
    def get(self, request):
        return Response(UserSerializer(request.user).data)