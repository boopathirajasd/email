from django.apps import AppConfig  # Base class for app configuration


class AccountsConfig(AppConfig):  # Configuration for the accounts app
    default_auto_field = 'django.db.models.BigAutoField'  # Primary key type
    name = 'accounts'  # App name
