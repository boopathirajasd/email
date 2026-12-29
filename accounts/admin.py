from django.contrib import admin  # Admin site
from django.contrib.auth.admin import UserAdmin  # Standard user admin
from .models import User  # Custom user


@admin.register(User)  # Register User in admin
class CustomUserAdmin(UserAdmin):  # Admin options for User
    extra = ('Additional Information', {'fields': ('role', 'phone', 'location', 'qualification', 'register_number', 'college', 'department', 'batch')})  # Extra section
    fieldsets = UserAdmin.fieldsets + (extra,)  # Add to edit page
    add_fieldsets = UserAdmin.add_fieldsets + (extra,)  # Add to creation page
    list_display = ('username', 'first_name', 'register_number', 'email', 'role', 'phone', 'batch', 'is_active')  # Table columns
    list_filter = ('role', 'batch', 'is_active', 'is_staff')  # Sidebar filters
    search_fields = ('username', 'first_name', 'register_number', 'email', 'phone', 'college')  # Search box fields
