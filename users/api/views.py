from django.core.exceptions import ValidationError
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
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

    @swagger_auto_schema(
        operation_summary="Запрос кода (Login)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={"phone": openapi.Schema(type=openapi.TYPE_STRING, description="Номер телефона")},
            required=["phone"],
        ),
        responses={
            200: openapi.Response(
                description="Код отправлен", examples={"application/json": {"message": "Код отправлен"}}
            ),
            400: openapi.Response(description="Ошибка валидации номера телефона"),
        },
    )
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

    @swagger_auto_schema(
        operation_summary="Верификация кода (Verify)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "phone": openapi.Schema(type=openapi.TYPE_STRING),
                "code": openapi.Schema(type=openapi.TYPE_STRING, description="4-значный код"),
            },
            required=["phone", "code"],
        ),
        responses={
            200: openapi.Response(
                description="Авторизация успешна",
                examples={
                    "application/json": {
                        "message": "Авторизация успешна",
                        "access": "eyJhbGci...",
                        "refresh": "eyJhbGci...",
                    }
                },
            ),
            400: openapi.Response(description="Ошибка (Неверный код или данные)"),
        },
    )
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

    @swagger_auto_schema(operation_summary="Просмотр профиля", responses={200: UserProfileSerializer()})
    def get(self, request):
        user = request.user
        serializer = UserProfileSerializer(user)
        return Response(serializer.data)


class ActivateInviteAPIView(APIView):
    """Контроллер для активации инвайт-кода другого пользователя."""

    permission_classes = (IsAuthenticated,)

    @swagger_auto_schema(
        operation_summary="Активация инвайта",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "invite_code": openapi.Schema(type=openapi.TYPE_STRING, description="Инвайт-код другого пользователя")
            },
            required=["invite_code"],
        ),
        responses={
            200: openapi.Response(
                description="Инвайт-код успешно активирован",
                examples={"application/json": {"message": "Инвайт-код успешно активирован"}},
            ),
            400: openapi.Response(description="Ошибка (Неверный код или данные)"),
        },
    )
    def post(self, request):
        invite_code = request.data.get("invite_code")
        if not invite_code:
            return Response({"error": "Введите инвайт-код."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            services.activate_user_invite(request.user, invite_code)
            return Response({"message": "Инвайт-код успешно активирован."}, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"error": e.message}, status=status.HTTP_400_BAD_REQUEST)
