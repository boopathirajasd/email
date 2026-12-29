from django.contrib.auth.models import AbstractUser  # Base user model
from django.db import models  # Django model fields


class User(AbstractUser):  # Custom user for Admin / Trainer / Student
    ROLE_CHOICES = [  # Allowed roles
        ('ADMIN', 'Admin'),  # Administrator
        ('TRAINER', 'Trainer'),  # Trainer
        ('STUDENT', 'Student'),  # Student
    ]  # End ROLE_CHOICES
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='STUDENT')  # User role
    phone = models.CharField(max_length=15, blank=True)  # Phone number
    location = models.CharField(max_length=100, blank=True)  # Location
    qualification = models.CharField(max_length=100, blank=True)  # Educational qualification
    register_number = models.CharField(max_length=30, unique=True, null=True, blank=True)  # Roll / register number (unique per student)
    college = models.CharField(max_length=150, blank=True)  # College or institution name
    department = models.CharField(max_length=100, blank=True)  # Department / course
    batch = models.CharField(max_length=50, blank=True)  # Training batch (example: 2026 Morning)

    @property  # Used like user.display_name in templates
    def display_name(self):  # Full name when available, otherwise the username
        return self.get_full_name().strip() or self.username  # Full name or username

    @property  # Used like user.profile_complete in templates
    def profile_complete(self):  # True when every detail needed to attend a test is filled
        return all([self.first_name, self.register_number, self.college, self.department, self.batch, self.phone])  # All required details present

    def __str__(self):  # Text shown for this object
        return f'{self.username} ({self.role})'  # Example: ravi (STUDENT)
