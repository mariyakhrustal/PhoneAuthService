from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.urls import reverse_lazy
from django.views.generic import DetailView, FormView

from users import services
from users.forms import ActivateInviteForm, CodeForm, PhoneForm
from users.models import User


class PhoneLoginView(FormView):
    """При вводе номера отправляет пользователю 4-значный код подтверждения."""

    template_name = "users/login.html"
    form_class = PhoneForm
    success_url = reverse_lazy("users:verify")

    def form_valid(self, form):
        phone = form.cleaned_data["phone"]
        user, _ = User.objects.get_or_create(phone=phone)
        services.generate_and_save_auth_code(user)
        self.request.session["user_phone"] = phone
        return super().form_valid(form)


class PhoneVerifyView(FormView):
    """При правильном вводе кода подтверждения авторизует пользователя."""

    template_name = "users/verify.html"
    form_class = CodeForm
    success_url = reverse_lazy("users:profile")

    def form_valid(self, form):
        code = form.cleaned_data["code"]
        phone = self.request.session.get("user_phone")
        if not phone:
            form.add_error(None, "Введите номер телефона снова.")
            return self.form_invalid(form)
        try:
            user = services.verify_auth_code(phone, code)
            login(self.request, user)
            return super().form_valid(form)
        except ValidationError as e:
            form.add_error("code", e.message)
            return self.form_invalid(form)


class ProfileView(LoginRequiredMixin, DetailView):
    """Контроллер для отображения профиля пользователя."""

    model = User
    template_name = "users/profile.html"

    def get_object(self):
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["referrals"] = self.request.user.referrals.all()
        return context


class ActivateInviteView(LoginRequiredMixin, FormView):
    """Контроллер для активации инвайт-кода другого пользователя."""

    template_name = "users/activate_invite.html"
    form_class = ActivateInviteForm
    success_url = reverse_lazy("users:profile")

    def form_valid(self, form):
        invite_code = form.cleaned_data["invite_code"]
        try:
            services.activate_user_invite(self.request.user, invite_code)
            return super().form_valid(form)
        except ValidationError as e:
            form.add_error("invite_code", e.message)
            return self.form_invalid(form)
