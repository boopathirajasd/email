from io import StringIO
from django.core import mail
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from exams.models import ModelTest, ExamAttempt, TestAssignment


class EmailAndApproval(TestCase):
    def setUp(self):
        call_command('create_demo_data', stdout=StringIO())
        call_command('add_100_mark_test', stdout=StringIO())
        self.test = ModelTest.objects.get(title='100 Mark Skill Assessment')

    def test_register_email_link_wait_allow_start(self):
        data = {'first_name': 'Meena', 'username': 'meena', 'register_number': 'M1', 'email': 'meena@example.com', 'phone': '9', 'college': 'C',
                'department': 'D', 'batch': 'B', 'location': 'L', 'qualification': 'Q', 'password1': 'Str0ng!Pass99', 'password2': 'Str0ng!Pass99'}
        self.client.post(reverse('register'), data)
        self.assertEqual(len(mail.outbox), 1)
        link = reverse('take_test', args=[self.test.id])
        self.assertIn('http://testserver' + link, mail.outbox[0].body)
        self.assertNotIn('Str0ng!Pass99', mail.outbox[0].body)
        login_url = self.client.get(link).url  # Not logged in: goes to login and remembers the link
        r = self.client.post(login_url, {'username': 'meena', 'password': 'Str0ng!Pass99'})
        self.assertEqual(r.url, link)
        self.assertContains(self.client.get(link), 'Waiting for admin permission')
        self.assertFalse(ExamAttempt.objects.exists())  # Cannot start without permission
        a = TestAssignment.objects.get(student__username='meena')
        self.assertFalse(self.client.get(reverse('approval_state', args=[a.id])).json()['approved'])
        self.assertEqual(self.client.post(reverse('start_requests'), {'allow': a.id}).status_code, 403)  # Student cannot self-allow
        self.client.logout()
        self.client.login(username='admin', password='Admin@12345')
        self.assertContains(self.client.get(reverse('start_requests')), 'Meena')
        self.client.post(reverse('start_requests'), {'allow': a.id})
        self.client.logout()
        self.client.login(username='meena', password='Str0ng!Pass99')
        self.assertContains(self.client.get(link), 'Allow camera')
        self.assertEqual(ExamAttempt.objects.count(), 1)

    def test_login_ignores_outside_address(self):
        r = self.client.post(reverse('login') + '?next=https://evil.example.com/', {'username': 'student1', 'password': 'Student@12345'})
        self.assertEqual(r.url, reverse('dashboard'))

    def test_demo_command_repairs_admin_role(self):
        User.objects.filter(username='admin').update(role='STUDENT')
        call_command('create_demo_data', stdout=StringIO())
        self.assertEqual(User.objects.get(username='admin').role, 'ADMIN')
