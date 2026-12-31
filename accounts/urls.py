"""URL routes for authentication and user/role management."""

from django.contrib.auth import views as auth_views
from django.urls import path

from accounts.views import user_management_view

app_name = "accounts"

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("users/", user_management_view, name="user_management"),
]
