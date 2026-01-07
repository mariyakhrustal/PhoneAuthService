import random
import secrets
import time
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import DetailView, FormView

from users.forms import ActivateInviteForm, CodeForm, PhoneForm
from users.models import User


class PhoneLoginView(FormView):
    template_name = "users/login.html"
    form_class = PhoneForm
    success_url = reverse_lazy("users:verify")

    def form_valid(self, form):
        phone = form.cleaned_data["phone"]
        time.sleep(2)
        code = str(random.randint(1000, 9999))
        user, created = User.objects.get_or_create(phone=phone)
        user.auth_code = code
        user.auth_code_created_at = timezone.now()
        user.save()

        # Печатаем в консоль (имитация SMS)
        print(f"Код подтверждения для {phone}: {code}")

        self.request.session["user_phone"] = phone
        return super().form_valid(form)


class PhoneVerifyView(FormView):
    template_name = "users/verify.html"
    form_class = CodeForm
    success_url = reverse_lazy("users:profile")

    def form_valid(self, form):
        code = form.cleaned_data["code"]
        phone = self.request.session.get("user_phone")

        if not phone:
            messages.error(self.request, "Сессия истекла. Введите номер телефона снова.")
            return redirect("users:login")

        user = User.objects.filter(phone=phone, auth_code=code).first()

        if not user:
            form.add_error("code", "Неверный код.")
            return self.form_invalid(form)

        if user.auth_code_created_at and timezone.now() - user.auth_code_created_at > timedelta(minutes=1):
            user.auth_code = None
            user.save()
            messages.warning(self.request, "Срок действия кода истек. Запросите новый.")
            return redirect("users:login")

        login(self.request, user)
        user.auth_code = None
        user.save()
        return super().form_valid(form)


class ProfileView(DetailView):
    model = User
    template_name = "users/profile.html"

    def get_object(self):
        user = self.request.user
        # Генерируем invite_code если ещё нет
        if not user.invite_code:
            user.invite_code = secrets.token_hex(3)  # 6 символов
            user.save()
        return user


class ActivateInviteView(LoginRequiredMixin, FormView):
    template_name = "users/activate_invite.html"
    form_class = ActivateInviteForm
    success_url = reverse_lazy("users:profile")

    def form_valid(self, form):
        code = form.cleaned_data["invite_code"]
        inviter = User.objects.filter(invite_code=code).first()
        if not inviter:
            form.add_error("invite_code", "Код не найден")
            return self.form_invalid(form)
        user = self.request.user
        if user.activated_invite_code:
            form.add_error(None, "Инвайт-код уже активирован")
            return self.form_invalid(form)
        user.activated_invite_code = inviter
        user.save()
        return super().form_valid(form)
