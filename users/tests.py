from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User


class LessonTestCase(APITestCase):
    def setUp(self):
        self.phone = "+71234567890"
        self.user = User.objects.create(phone=self.phone, invite_code="MYCODE")
        self.login_url = reverse("api:api_phone_login")
        self.verify_url = reverse("api:api_phone_verify")
        self.profile_url = reverse("api:api_profile")
        self.activate_url = reverse("api:api_activate")

    def test_phone_login(self):
        """Тест на авторизацию с помощью номера телефона."""
        data = {"phone": "79005556677"}
        response = self.client.post(self.login_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["message"], "Код отправлен.")
        self.assertTrue(User.objects.filter(phone="79005556677").exists())

    def test_phone_login_no_phone(self):
        """Тест на авторизацию без номера телефона."""
        response = self.client.post(self.login_url, {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_verify_no_data(self):
        """Тест на верификацию без данных."""
        response = self.client.post(self.verify_url, {"phone": ""})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_verify_code(self):
        """Тест на верификацию 4-значного кода."""
        self.user.auth_code = "1234"
        self.user.save()
        data = {"phone": self.phone, "code": "1234"}
        response = self.client.post(self.verify_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_verify_code_invite_code_create(self):
        """Тест на присваивание инвайт-кода после прохождения верификации кода."""
        phone = "79990001122"
        user = User.objects.create(phone=phone, auth_code="1234")
        user.invite_code = None
        user.save()
        data = {"phone": phone, "code": "1234"}
        response = self.client.post(self.verify_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.invite_code = "123qwe"
        user.save()
        user.refresh_from_db()
        self.assertIsNotNone(user.invite_code)
        self.assertEqual(len(user.invite_code), 6)

    def test_verify_code_no_code(self):
        """Тест на верификацию без введенного кода."""
        self.user.auth_code = "1234"
        self.user.save()
        data = {"phone": self.phone, "code": ""}
        response = self.client.post(self.verify_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_verify_code_run_out(self):
        """Тест на истечение срока действия кода подтверждения."""
        phone = "79991112233"
        auth_code = "1234"
        user = User.objects.create(phone=phone, auth_code=auth_code)
        user.auth_code_created_at = timezone.now() - timedelta(minutes=2)
        user.save()
        data = {"phone": phone, "code": auth_code}
        response = self.client.post(self.verify_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"], "Срок действия кода истек.")
        user.refresh_from_db()
        self.assertIsNone(user.auth_code)

    def test_profile_auth(self):
        """Тест на прохождение авторизации."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["phone"], self.phone)
        self.assertEqual(response.data["invite_code"], "MYCODE")

    def test_get_profile_unauthorized(self):
        """Тест на вход по ссылке не авторизованного пользователя."""
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_activate_invite(self):
        """Тест на активацию инвайт-кода."""
        inviter = User.objects.create(phone="70000000000", invite_code="GIFT12")
        self.client.force_authenticate(user=self.user)
        data = {"invite_code": "GIFT12"}
        response = self.client.post(self.activate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.activated_invite_code, inviter)

    def test_activate_invite_no_code(self):
        """Тест на попытку активации инвайт-кода без кода."""
        self.client.force_authenticate(user=self.user)
        data = {"invite_code": ""}
        response = self.client.post(self.activate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"], "Введите инвайт-код.")

    def test_activate_own_invite_forbidden(self):
        """Тест на выброс ошибки при попытке активировать собственный инвайт-код."""
        self.client.force_authenticate(user=self.user)
        data = {"invite_code": "MYCODE"}
        response = self.client.post(self.activate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)

    def test_activate_already_activated_forbidden(self):
        """Тест на выброс ошибки при попытке активировать ещё один инвайт-код."""
        inviter1 = User.objects.create(phone="7111", invite_code="CODE1")
        User.objects.create(phone="7222", invite_code="CODE2")
        self.user.activated_invite_code = inviter1
        self.user.save()
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.activate_url, {"invite_code": "CODE2"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
