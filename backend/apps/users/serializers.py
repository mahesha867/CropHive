from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import UserRole

User = get_user_model()

PUBLIC_REGISTRATION_ROLES = (
    UserRole.FARMER,
    UserRole.FPO_MANAGER,
    UserRole.BUYER,
    UserRole.TRANSPORTER,
)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    role = serializers.ChoiceField(
        choices=[(r.value, r.label) for r in PUBLIC_REGISTRATION_ROLES],
        default=UserRole.BUYER,
    )

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "password",
            "first_name",
            "last_name",
            "phone",
            "role",
            "preferred_language",
        )
        read_only_fields = ("id",)

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "phone",
            "role",
            "preferred_language",
            "is_verified",
            "date_joined",
        )
        read_only_fields = ("id", "username", "role", "is_verified", "date_joined")


class AdminUserManageSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "phone",
            "role",
            "preferred_language",
            "is_verified",
            "is_active",
            "date_joined",
        )
        read_only_fields = ("id", "username", "date_joined")
