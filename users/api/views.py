import random
import time
from datetime import timedelta

from django.contrib.auth import login
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import User


class PhoneLoginAPIView(APIView):
    def post(self, request):
        phone = request.data.get("phone")
        if not phone:
            return Response({"error": "Укажите номер телефона!"}, status=status.HTTP_400_BAD_REQUEST)

        user, created = User.objects.get_or_create(phone=phone)
        time.sleep(2)
        code = str(random.randint(1000, 9999))
        user.auth_code = code
        user.auth_code_created_at = timezone.now()
        user.save()

        print(f"Код подтверждения для {phone}: {code}.")

        return Response({"message": "Код отправлен."}, status=status.HTTP_200_OK)


class PhoneVerifyAPIView(APIView):
    def post(self, request):
        phone = request.data.get("phone")
        code = request.data.get("code")
        if not phone or not code:
            return Response({"detail": "Телефон и код обязательны!"}, status=status.HTTP_400_BAD_REQUEST)
        user = User.objects.filter(phone=phone, auth_code=code).first()
        if not user:
            return Response({"detail": "Неверный код."}, status=status.HTTP_400_BAD_REQUEST)
        if user.auth_code_created_at and timezone.now() - user.auth_code_created_at > timedelta(minutes=1):
            return Response({"detail": "Код просрочен."}, status=status.HTTP_400_BAD_REQUEST)
        login(request, user)
        user.auth_code = None
        user.auth_code_created_at = None
        user.save()
        return Response({"detail": "Авторизация прошла."}, status=status.HTTP_200_OK)
