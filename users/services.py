import random
import secrets
import time
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.utils import timezone

from users.models import User


def generate_and_save_auth_code(user):
    """Генерирует код подтверждения и сохраняет в БД."""
    time.sleep(2)
    code = str(random.randint(1000, 9999))
    user.auth_code = code
    user.auth_code_created_at = timezone.now()
    user.save()
    print(f"Код подтверждения для {user.phone}: {code}")
    return code


def verify_auth_code(phone, code):
    """Проверяет код и возвращает пользователя или ошибку."""
    user = User.objects.filter(phone=phone, auth_code=code).first()
    if not user:
        raise ValidationError("Неверный код.")
    if user.auth_code_created_at and timezone.now() - user.auth_code_created_at > timedelta(minutes=1):
        user.auth_code = None
        user.save()
        raise ValidationError("Срок действия кода истек.")
    if not user.invite_code:
        user.invite_code = secrets.token_hex(3)
    user.auth_code = None
    user.auth_code_created_at = None
    user.save()
    return user


def activate_user_invite(user, invite_code):
    """Логика активации чужого инвайт-кода."""
    if user.activated_invite_code:
        raise ValidationError("Инвайт-код уже был активирован ранее.")
    inviter = User.objects.filter(invite_code=invite_code).first()
    if not inviter:
        raise ValidationError("Код не найден.")
    if inviter == user:
        raise ValidationError("Нельзя активировать собственный код.")
    user.activated_invite_code = inviter
    user.save()
    return inviter
