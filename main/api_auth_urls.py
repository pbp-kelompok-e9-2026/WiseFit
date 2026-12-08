from django.urls import path

from . import api_auth_views as v

app_name = "auth_api"

urlpatterns = [
    path("register/", v.RegisterView.as_view(), name="register"),
    path("login/", v.LoginView.as_view(), name="login"),
    path("logout/", v.LogoutView.as_view(), name="logout"),
    path("me/", v.MeView.as_view(), name="me"),
]