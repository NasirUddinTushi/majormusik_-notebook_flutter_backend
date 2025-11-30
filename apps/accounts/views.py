import random
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.tokens import RefreshToken
from .models import CustomUser, PasswordResetCode
from django.core.mail import send_mail
from .serializers import RegisterSerializer, LoginSerializer, ProfileSerializer
import secrets


# Register View
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            response_data = {
                "code": status.HTTP_201_CREATED,
                "message": "User registered successfully",
                "data": serializer.data
            }
            return Response(response_data, status.HTTP_201_CREATED)

        raise ValidationError(serializer.errors)


# login view with access token, user id and email in response
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            user = authenticate(request, email=email, password=password)

            if user is not None:
                refresh = RefreshToken.for_user(user)


                # first time login check
                is_first_time = user.is_first_login
                if user.is_first_login:
                    user.is_first_login = False
                    user.save(update_fields=["is_first_login"])

                response_data = {
                    "status": status.HTTP_200_OK,
                    "success": True,
                    "user_id": user.id,
                    "is_first_login": is_first_time,
                    "email": user.email,
                    "access": str(refresh.access_token),
                }
                return Response(response_data, status=status.HTTP_200_OK)
            else:
                return Response({
                    "success": False,
                    "message": "Invalid credentials",
                    "status": status.HTTP_401_UNAUTHORIZED
                }, status=status.HTTP_401_UNAUTHORIZED)
        return Response({
            "success": False,
            "message": "Login failed",
            "data": serializer.errors,
            "status": status.HTTP_400_BAD_REQUEST
        }, status=status.HTTP_400_BAD_REQUEST)


# check email
class CheckEmailRegisteredView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get("email")

        if not email:
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "Email is required"
            }, status=status.HTTP_400_BAD_REQUEST)

        is_registered = CustomUser.objects.filter(email=email).exists()

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "is_registered": is_registered,
            "message": "Email exists" if is_registered else "Email does not exist"
        }, status=status.HTTP_200_OK)


# Profile View
class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = ProfileSerializer(request.user)
        response = {
            "status": status.HTTP_200_OK,
            "success": True,
            "data": serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)

    def put(self, request):
        serializer = ProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            response = {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": "Profile updated successfully",
                "data": serializer.data
            }
            return Response(response, status=status.HTTP_200_OK)
        response = {
            "status": status.HTTP_400_BAD_REQUEST,
            "success": False,
            "message": "Profile update failed",
            "data": serializer.errors
        }
        return Response(response, status=status.HTTP_400_BAD_REQUEST)


# password change
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")
        confirm_password = request.data.get("confirm_password")

        if not request.user.check_password(old_password):
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "Old password is incorrect."
            }, status=status.HTTP_400_BAD_REQUEST)

        if new_password != confirm_password:
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "New passwords do not match."
            }, status=status.HTTP_400_BAD_REQUEST)

        request.user.set_password(new_password)
        request.user.save()

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Password changed successfully."
        }, status=status.HTTP_200_OK)


# forgetpassword
class SendResetCodeView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")

        if not email:
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "Email is required"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Check if email exists in the user table
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response({
                "status": status.HTTP_404_NOT_FOUND,
                "success": False,
                "message": "User with this email does not exist"
            }, status=status.HTTP_404_NOT_FOUND)

        # Delete existing OTPs for this email
        PasswordResetCode.objects.filter(email=email).delete()

        # Create new 4-digit OTP (cryptographically secure)
        code = f"{secrets.randbelow(10**4):04d}"

        PasswordResetCode.objects.create(email=email, user=user, code=code)

        # Send OTP to email
        send_mail(
            subject="Your OTP Code",
            message=f"Your reset code is: {code}",
            from_email="noreply@example.com",
            recipient_list=[email]
        )

        # Return response with email and code
        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Reset code sent to your email",
            "data": {
                "email": email,
                "code": code
            }
        }, status=status.HTTP_200_OK)


class VerifyResetCodeView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        code = request.data.get("code")

        try:
            user = CustomUser.objects.get(email=email)
            reset = PasswordResetCode.objects.get(user=user, code=code, is_used=False)
        except (CustomUser.DoesNotExist, PasswordResetCode.DoesNotExist):
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "Invalid or expired verification code."
            }, status=status.HTTP_400_BAD_REQUEST)

        if reset.is_expired():
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "Verification code has expired."
            }, status=status.HTTP_400_BAD_REQUEST)

        reset.is_used = True
        reset.reset_token = secrets.token_hex(12)
        reset.save()

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Verification successful.",
            "data": {
                "reset_token": reset.reset_token
            }
        }, status=status.HTTP_200_OK)


class ResetPasswordWithTokenView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        reset_token = request.data.get("reset_token")
        password = request.data.get("password")
        confirm_password = request.data.get("confirm_password")

        if password != confirm_password:
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "Passwords do not match."
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            reset = PasswordResetCode.objects.get(reset_token=reset_token, is_used=True)
        except PasswordResetCode.DoesNotExist:
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "Invalid or expired reset token."
            }, status=status.HTTP_400_BAD_REQUEST)

        if reset.is_expired():
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "Reset token has expired."
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = CustomUser.objects.get(email=reset.email)
        except CustomUser.DoesNotExist:
            return Response({
                "status": status.HTTP_404_NOT_FOUND,
                "success": False,
                "message": "User not found."
            }, status=status.HTTP_404_NOT_FOUND)

        user = reset.user

        user.set_password(password)
        user.save()

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Password has been reset successfully."
        }, status=status.HTTP_200_OK)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Logout successful. Please delete the access token from client."
        }, status=status.HTTP_200_OK)
