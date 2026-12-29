from django.contrib import admin  # Admin site
from .models import SecurityIncident  # Incident model


@admin.register(SecurityIncident)  # Register SecurityIncident in admin
class SecurityIncidentAdmin(admin.ModelAdmin):  # Admin options
    list_display = ('student', 'description', 'reviewed', 'approved_by', 'created_at')  # Columns
    list_filter = ('reviewed',)  # Sidebar filter
