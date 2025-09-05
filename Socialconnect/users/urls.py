from django.urls import path
from .views import RegisterView, VerifyEmailView,LoginView,PasswordResetView,PasswordResetConfirmView,ChangePasswordView,LogoutView
from rest_framework_simplejwt.views import TokenRefreshView
urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("verify/", VerifyEmailView.as_view(), name="verify"),
    path("login/", LoginView.as_view(), name="login"),
    path("password-reset/", PasswordResetView.as_view(), name="password-reset"),
    path("password-reset-confirm/", PasswordResetConfirmView.as_view(), name="password-reset-confirm"),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),  
    path("logout/", LogoutView.as_view(), name="logout"),
]
