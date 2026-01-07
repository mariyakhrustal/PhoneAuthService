from django.contrib.auth.views import LogoutView
from django.urls import path
from django.views.generic import TemplateView

from users.apps import UsersConfig
from users.views import ActivateInviteView, PhoneLoginView, PhoneVerifyView, ProfileView

app_name = UsersConfig.name

urlpatterns = [
    path("", TemplateView.as_view(template_name="users/home.html"), name="home"),
    path("login/", PhoneLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("verify/", PhoneVerifyView.as_view(), name="verify"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("profile/activate-invite/", ActivateInviteView.as_view(), name="activate_invite"),
]
