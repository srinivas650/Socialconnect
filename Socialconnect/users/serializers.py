# users/serializers.py
import re
from datetime import timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework_simplejwt.tokens import AccessToken
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from django.contrib.auth.password_validation import validate_password
from rest_framework.exceptions import ValidationError


USERNAME_RE = re.compile(r'^[A-Za-z0-9_]{3,30}$')# username validation

class RegistrationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(allow_blank=True, required=False)
    last_name = serializers.CharField(allow_blank=True, required=False)

    def validate_username(self, value):
        if not USERNAME_RE.match(value):
            raise serializers.ValidationError(
                "Username must be 3–30 chars: letters, digits, or underscore only."
            )
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already taken.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered.")
        return value

    def create(self, validated_data):
        # Create inactive user
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
        )
        user.is_active = False
        user.save()

        # Create a JWT for verification
        token = AccessToken.for_user(user)
        token.set_exp(lifetime=timedelta(days=2))  
        verify_url = f"http://localhost:8000/api/auth/verify/?token={str(token)}"
        send_mail(
            subject="Verify your email",
            message=f"Hello {user.username}, verify your account:\n{verify_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )
        return user

#--------------LOGIN---------------------------#    

class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField()  # can be email or username
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        identifier = data.get("identifier")
        password = data.get("password")

        # Try username first
        user = User.objects.filter(username=identifier).first()
        if not user:
            # Try email if username not found
            user = User.objects.filter(email=identifier).first()

        if not user:
            raise serializers.ValidationError("Invalid username/email or password")# raise an error that invaild Credentials

        # Authenticate
        user = authenticate(username=user.username, password=password)
        if not user:
            raise serializers.ValidationError("Invalid username/email or password")

        if not user.is_active:
            raise serializers.ValidationError("Account is not active. Verify your email.")

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        # Update last login timestamp
        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "last_login": user.last_login,
            }
        }



# ---------------- Password Reset ----------------
class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()

class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)  # use Django’s built-in password validators
        return value

# ---------------- Change Password ----------------
class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value




