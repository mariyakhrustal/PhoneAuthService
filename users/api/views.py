from django.core.exceptions import ValidationError
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from users import services
from users.api.serializers import UserProfileSerializer
from users.models import User


class PhoneLoginAPIView(APIView):
    """При вводе номера отправляет пользователю 4-значный код подтверждения."""

    authentication_classes = []
    permission_classes = (AllowAny,)

    def post(self, request):
        phone = request.data.get("phone")
        if not phone:
            return Response({"error": "Номер телефона обязателен!"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user, _ = User.objects.get_or_create(phone=phone)
            services.generate_and_save_auth_code(user)
            return Response({"message": "Код отправлен."}, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"error": e.message}, status=status.HTTP_400_BAD_REQUEST)


class PhoneVerifyAPIView(APIView):
    """При правильном вводе кода подтверждения авторизует пользователя."""

    authentication_classes = []
    permission_classes = (AllowAny,)

    def post(self, request):
        phone = request.data.get("phone")
        code = request.data.get("code")
        if not phone or not code:
            return Response({"error": "Номер телефона и код обязательны!"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = services.verify_auth_code(phone, code)
            refresh = RefreshToken.for_user(user)
            return Response(
                {
                    "message": "Авторизация успешна",
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                }
            )
        except ValidationError as e:
            return Response({"error": e.message}, status=status.HTTP_400_BAD_REQUEST)


class ProfileAPIView(APIView):
    """Контроллер для отображения профиля пользователя."""

    permission_classes = (IsAuthenticated,)

    def get(self, request):
        user = request.user
        serializer = UserProfileSerializer(user)
        return Response(serializer.data)


class ActivateInviteAPIView(APIView):
    """Контроллер для активации инвайт-кода другого пользователя."""

    permission_classes = (IsAuthenticated,)

    def post(self, request):
        invite_code = request.data.get("invite_code")
        if not invite_code:
            return Response({"error": "Введите инвайт-код."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            services.activate_user_invite(request.user, invite_code)
            return Response({"message": "Инвайт-код успешно активирован."}, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"error": e.message}, status=status.HTTP_400_BAD_REQUEST)
