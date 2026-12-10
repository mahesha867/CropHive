from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "phone", "role", "preferred_language", "is_verified", "is_active")
    list_filter = ("role", "preferred_language", "is_verified", "is_active")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("CropHive", {"fields": ("phone", "role", "preferred_language", "is_verified")}),
    )
