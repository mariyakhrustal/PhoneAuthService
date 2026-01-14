from django.contrib.auth.models import AbstractUser
from django.db import models

NULLABLE = {"blank": True, "null": True}


class User(AbstractUser):
    username = None

    phone = models.CharField(
        max_length=15, unique=True, verbose_name="Номер телефона", help_text="Введите номер телефона"
    )
    auth_code = models.CharField(
        max_length=4, **NULLABLE, verbose_name="Код подтверждения", help_text="Введите код подтверждения"
    )
    auth_code_created_at = models.DateTimeField(
        **NULLABLE,
        verbose_name="Время создания кода авторизации",
    )
    invite_code = models.CharField(max_length=6, **NULLABLE, unique=True, verbose_name="Личный инвайт-код")
    activated_invite_code = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        **NULLABLE,
        related_name="referrals",
        verbose_name="Активированный код реферера",
    )

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = []

    def __str__(self):
        return f"{self.phone}"

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
