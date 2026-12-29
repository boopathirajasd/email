from django.apps import AppConfig  # Base class for app configuration


class TrainingConfig(AppConfig):  # Configuration for the training app
    default_auto_field = 'django.db.models.BigAutoField'  # Primary key type
    name = 'training'  # App name
