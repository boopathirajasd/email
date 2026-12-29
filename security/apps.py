from django.apps import AppConfig  # Base class for app configuration


class SecurityConfig(AppConfig):  # Configuration for the security app
    default_auto_field = 'django.db.models.BigAutoField'  # Primary key type
    name = 'security'  # App name
