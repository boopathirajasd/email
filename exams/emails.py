from django.conf import settings  # Email settings
from django.core.mail import send_mail  # Send one email
from django.urls import reverse  # Build URLs
import logging  # Record failures

from .models import TestAssignment  # Assigned tests

log = logging.getLogger(__name__)


def send_test_links(request, student):  # Email the links of the student's pending tests. Returns True when sent.
    assignments = TestAssignment.objects.filter(student=student, is_active=True, model_test__is_published=True).select_related('model_test').order_by('model_test__test_number')
    if not student.email or not assignments:
        return False
    base = settings.SITE_URL or request.build_absolute_uri('/').rstrip('/')
    lines = [f'{a.model_test.title} ({a.model_test.total_marks} marks, {a.model_test.duration_minutes} minutes)\n{base}{reverse("take_test", args=[a.model_test_id])}' for a in assignments]
    body = (f'Hello {student.display_name},\n\nYour assessment is ready.\nUsername: {student.username}\n\n'
            + '\n\n'.join(lines)
            + '\n\nSteps: click the link, login, wait for the admin to allow you, then start the test.\n\nRaja Nivi Center')
    try:
        count = send_mail('Raja Nivi Center - your assessment link', body, settings.DEFAULT_FROM_EMAIL, [student.email])
        return count == 1 and not settings.EMAIL_BACKEND.endswith('console.EmailBackend')  # Console mode only prints
    except Exception:  # Wrong password, no internet... registration must still work
        log.exception('Could not send the test link email')
        return False
