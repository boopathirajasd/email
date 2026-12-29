from io import StringIO  # Hide command messages
from django.core.management import call_command  # Run commands
from django.test import TestCase  # Test base class
from django.urls import reverse  # Build URLs

from accounts.models import User
from exams.code_marking import mark_code
from exams.models import ModelTest, ExamAttempt, TestAssignment
from exams.question_bank import BANK
from exams.tests import post_json


class NewFeatures(TestCase):
    def setUp(self):
        call_command('create_demo_data', stdout=StringIO())
        call_command('add_language_tests', stdout=StringIO())
        ModelTest.objects.update(need_approval=False)  # Start permission is tested separately
        self.test = ModelTest.objects.get(title='Python Programming Test')

    def login(self, name):
        self.client.login(username=name, password='Trainer@12345' if name == 'trainer1' else 'Student@12345')

    def test_command_is_safe_to_repeat(self):
        u = User.objects.get(username='admin'); u.set_password('Changed!12345'); u.save()
        before = ModelTest.objects.count()
        call_command('add_language_tests', stdout=StringIO())
        self.assertEqual(ModelTest.objects.count(), before)
        self.assertTrue(User.objects.get(username='admin').check_password('Changed!12345'))
        self.assertTrue(all(ModelTest.objects.filter(title=f'{l} Programming Test', total_marks=18).exists() for l in BANK))

    def test_every_sample_gets_full_marks(self):
        for language, data in BANK.items():
            for _, sample, _, rubric in data['CODE']:
                self.assertEqual(mark_code(sample, rubric, language, 5)['awarded'], 5, (language, sample))

    def submit_partial(self):
        self.client.get(reverse('logout'))
        TestAssignment.objects.create(student=User.objects.get(username='student1'), model_test=self.test)
        self.login('student1')
        self.client.get(reverse('take_test', args=[self.test.id]))
        attempt = ExamAttempt.objects.get(model_test=self.test)
        post_json(self.client, reverse('api_start', args=[attempt.id]), {'declaration': True})
        code = list(self.test.questions.filter(qtype='CODE'))
        mcq = self.test.questions.filter(qtype='MCQ').first()
        answers = {str(mcq.id): mcq.answer, str(code[0].id): 'n = int(input())\nif n:\n    pass'}  # 1 mark out of 5
        r = post_json(self.client, reverse('api_submit', args=[attempt.id]), {'answers': answers})
        self.assertTrue(r.json()['ok'])
        attempt.refresh_from_db()
        return attempt, code

    def test_partial_marks_and_result(self):
        attempt, code = self.submit_partial()
        self.assertEqual(attempt.score, 2)  # 1 MCQ + 1 program mark
        page = self.client.get(reverse('exam_result', args=[attempt.id]))
        self.assertContains(page, '1/5 marks')
        self.assertContains(page, 'Partial marks')
        self.assertContains(page, 'Checks remainder')
        self.assertNotContains(page, 'Save marks')

    def test_checks_hidden_when_answers_hidden(self):
        self.test.show_answers = False; self.test.save()
        attempt, _ = self.submit_partial()
        page = self.client.get(reverse('exam_result', args=[attempt.id]))
        self.assertContains(page, '1/5 marks')
        self.assertNotContains(page, 'Checks remainder')

    def test_trainer_can_change_marks_but_student_cannot(self):
        attempt, code = self.submit_partial()
        url = reverse('set_code_marks', args=[attempt.id, code[0].id])
        self.assertEqual(self.client.post(url, {'marks': 5}).status_code, 403)
        self.client.logout(); self.login('trainer1')
        for bad in ['9', '-1', 'x']:
            self.client.post(url, {'marks': bad})
        attempt.refresh_from_db(); self.assertEqual(attempt.score, 2)
        self.client.post(url, {'marks': '4', 'note': 'Good try'})
        attempt.refresh_from_db(); self.assertEqual(attempt.score, 5)
        self.assertContains(self.client.get(reverse('exam_result', args=[attempt.id])), 'Good try')

    def test_auto_assign_to_new_student(self):
        self.login('trainer1')
        self.client.post(reverse('assign_center'), {'action': 'auto', 'auto': [self.test.id]})
        other = ModelTest.objects.get(title='Java Programming Test')
        data = {'first_name': 'New One', 'username': 'newone', 'register_number': 'N1', 'email': 'n@x.com', 'phone': '9', 'college': 'C', 'department': 'D',
                'batch': 'B', 'location': 'L', 'qualification': 'Q', 'password1': 'Str0ng!Pass99', 'password2': 'Str0ng!Pass99', 'tests': [other.id]}
        self.assertRedirects(self.client.post(reverse('add_student'), data), reverse('add_student'))
        got = set(TestAssignment.objects.filter(student__username='newone').values_list('model_test_id', flat=True))
        self.assertEqual(got, {self.test.id, other.id})

    def test_bulk_assign_and_student_blocked(self):
        ids = list(ModelTest.objects.filter(title__endswith='Programming Test').values_list('id', flat=True))
        s = User.objects.get(username='student2')
        self.login('student1')
        self.assertEqual(self.client.get(reverse('assign_center')).status_code, 403)
        self.assertEqual(self.client.get(reverse('add_student')).status_code, 403)
        self.client.logout(); self.login('trainer1')
        self.client.post(reverse('assign_center'), {'action': 'assign', 'tests': ids, 'students': [s.id]})
        self.assertEqual(TestAssignment.objects.filter(student=s, model_test_id__in=ids).count(), 9)
