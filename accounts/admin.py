from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['id', 'username', 'email', 'role', 'auth_provider', 'is_active', 'created_at']
    list_filter = ['role', 'auth_provider', 'is_active']
    search_fields = ['username', 'email', 'display_name']
    ordering = ['-created_at']
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Info', {'fields': ('email', 'display_name', 'role', 'auth_provider', 'is_super')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'display_name', 'role', 'password1', 'password2'),
        }),
    )