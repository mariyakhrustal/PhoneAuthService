from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from users.api.views import ActivateInviteAPIView, PhoneLoginAPIView, PhoneVerifyAPIView, ProfileAPIView
from users.apps import UsersConfig

app_name = UsersConfig.name

urlpatterns = [
    path("login/", PhoneLoginAPIView.as_view(), name="api_phone_login"),
    path("verify/", PhoneVerifyAPIView.as_view(), name="api_phone_verify"),
    path("profile/", ProfileAPIView.as_view(), name="api_profile"),
    path("activate/", ActivateInviteAPIView.as_view(), name="api_activate"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
