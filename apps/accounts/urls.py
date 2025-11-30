from django.urls import path
from .views import (
    RegisterView, ProfileView, LoginView, LogoutView,
    SendResetCodeView, VerifyResetCodeView, ResetPasswordWithTokenView, ChangePasswordView, CheckEmailRegisteredView
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="token_obtain_pair"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("change-password/", ChangePasswordView.as_view(), name="change_password"),
    #check exists email
    path('check-email/', CheckEmailRegisteredView.as_view(), name='check-email'),

    # Password Reset URLs
    path("password-reset/send-code/", SendResetCodeView.as_view(), name="send_reset_code"),
    path("password-reset/verify-code/", VerifyResetCodeView.as_view(), name="verify_reset_code"),
    path("password-reset/reset-with-token/", ResetPasswordWithTokenView.as_view(), name="reset_password_with_token"),

    # Logout
    path("logout/", LogoutView.as_view(), name="logout"),
]
