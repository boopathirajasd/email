from django.db.models.signals import post_save  # Runs after a row is saved
from django.dispatch import receiver  # Connect a function to a signal

from accounts.models import User  # Users
from .models import ModelTest, TestAssignment  # Exam models


@receiver(post_save, sender=User)
def assign_tests_to_new_student(sender, instance, created, raw=False, **kwargs):  # Every new student gets the "auto assign" tests
    if not created or raw or instance.role != 'STUDENT' or instance.is_superuser:
        return
    for test in ModelTest.objects.filter(auto_assign_new=True, is_published=True):
        TestAssignment.objects.get_or_create(student=instance, model_test=test)
