from django.contrib import admin  # Admin site
from .models import TrainingVideo  # Video model

admin.site.register(TrainingVideo)  # Manage videos in Django admin
