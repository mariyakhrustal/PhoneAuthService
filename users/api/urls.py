from django.urls import path

from users.api.views import PhoneLoginAPIView, PhoneVerifyAPIView
from users.apps import UsersConfig

app_name = UsersConfig.name

urlpatterns = [
    path("auth/login/", PhoneLoginAPIView.as_view(), name="api_phone_login"),
    path("auth/verify/", PhoneVerifyAPIView.as_view(), name="api_phone_verify"),
]
