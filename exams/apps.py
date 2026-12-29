from django.apps import AppConfig  # Base class for app configuration


class ExamsConfig(AppConfig):  # Configuration for the exams app
    default_auto_field = 'django.db.models.BigAutoField'  # Primary key type
    name = 'exams'  # App name

    def ready(self):  # Runs when Django starts
        from . import signals  # noqa: F401  (auto-assign tests to new students)
