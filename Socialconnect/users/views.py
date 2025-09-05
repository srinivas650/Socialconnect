from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken
from django.contrib.auth.models import User
from . serializers import RegistrationSerializer,LoginSerializer,PasswordResetSerializer,PasswordResetConfirmSerializer,ChangePasswordSerializer
from django.core.mail import send_mail
from rest_framework.permissions import IsAuthenticated
from django.conf import settings
from datetime import timedelta
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
class RegisterView(APIView):
    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"detail": "Account created. Check your email to verify."},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class VerifyEmailView(APIView):
    def get(self, request):
        token_str = request.GET.get("token")
        if not token_str:
            return Response({"detail": "Token is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            token = AccessToken(token_str)
            user_id = token["user_id"]
            user = User.objects.get(id=user_id)
        except Exception as e:
            return Response({"detail": "Invalid or expired token."}, status=status.HTTP_400_BAD_REQUEST)

        if user.is_active:
            return Response({"detail": "User already verified."}, status=status.HTTP_200_OK)

        user.is_active = True
        user.save()
        return Response({"detail": "Email verified. You can now log in."})


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    


# ---------------- Password Reset ----------------
class PasswordResetView(APIView):
    def post(self, request):
        serializer = PasswordResetSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data["email"]
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return Response({"detail": "If that email exists, a reset link was sent."}, status=200)

            # Create a short-lived JWT token (valid 1h)
            token = AccessToken.for_user(user)
            token.set_exp(lifetime=timedelta(hours=1))

            reset_url = f"http://localhost:8000/api/auth/password-reset-confirm/?token={str(token)}"
            send_mail(
                "Password Reset Request",
                f"Hello {user.username}, reset your password using:\n{reset_url}",
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
            )
            return Response({"detail": "Password reset link sent to your email."}, status=200)
        return Response(serializer.errors, status=400)


class PasswordResetConfirmView(APIView):
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        if serializer.is_valid():
            token_str = serializer.validated_data["token"]
            new_password = serializer.validated_data["new_password"]

            try:
                token = AccessToken(token_str)
                user = User.objects.get(id=token["user_id"])
            except Exception:
                return Response({"detail": "Invalid or expired token."}, status=400)

            user.set_password(new_password)
            user.save()
            return Response({"detail": "Password has been reset successfully."}, status=200)

        return Response(serializer.errors, status=400)


# ---------------- Change Password ----------------
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            old_password = serializer.validated_data["old_password"]
            new_password = serializer.validated_data["new_password"]

            user = request.user
            if not user.check_password(old_password):
                return Response({"detail": "Old password is incorrect."}, status=400)

            user.set_password(new_password)
            user.save()
            return Response({"detail": "Password changed successfully."}, status=200)

        return Response(serializer.errors, status=400)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()   # mark refresh token as invalid
            return Response({"detail": "Logout successful."}, status=200)
        except KeyError:
            return Response({"detail": "Refresh token required."}, status=400)
        except TokenError:
            return Response({"detail": "Invalid or expired token."}, status=400)


