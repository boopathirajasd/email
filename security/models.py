from django.conf import settings  # To reach AUTH_USER_MODEL
from django.db import models  # Django model fields


class SecurityIncident(models.Model):  # Red alert raised during an exam
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)  # Student involved
    attempt = models.ForeignKey('exams.ExamAttempt', on_delete=models.CASCADE, null=True, blank=True, related_name='incidents')  # Which attempt was locked
    description = models.TextField()  # Reason of the red alert
    reviewed = models.BooleanField(default=False)  # True once a trainer/admin gave permission
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_incidents')  # Who allowed the student
    approved_at = models.DateTimeField(null=True, blank=True)  # When permission was given
    created_at = models.DateTimeField(auto_now_add=True)  # When it happened

    def __str__(self):  # Text shown for this object
        return f'Incident: {self.student} ({"allowed" if self.reviewed else "pending"})'  # Readable text
