"""Accounts URL routing."""
from django.urls import path

from . import views

urlpatterns = [
    path("auth/register/", views.register, name="auth-register"),
    path("auth/login/", views.login, name="auth-login"),
    path("auth/profile/", views.profile, name="auth-profile"),
    path("auth/users/", views.user_list, name="auth-user-list"),
    path("auth/users/<uuid:user_id>/deactivate/", views.deactivate_account, name="auth-deactivate"),
]
