from io import StringIO
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from exams.models import ModelTest, ExamAttempt, TestAssignment
from exams.tests import post_json


class HundredMarkTest(TestCase):
    def setUp(self):
        call_command('create_demo_data', stdout=StringIO())
        call_command('add_100_mark_test', '--assign-all', stdout=StringIO())
        call_command('add_100_mark_test', stdout=StringIO())  # Safe to repeat
        ModelTest.objects.update(need_approval=False)  # Start permission is tested separately
        self.test = ModelTest.objects.get(title='100 Mark Skill Assessment')
        self.client.login(username='student1', password='Student@12345')

    def submit(self, change=None):
        self.client.get(reverse('take_test', args=[self.test.id]))
        attempt = ExamAttempt.objects.get(model_test=self.test)
        post_json(self.client, reverse('api_start', args=[attempt.id]), {'declaration': True})
        answers = {str(q.id): q.answer[0] if q.qtype == 'FILL' else q.answer for q in self.test.questions.all()}
        if change:
            change(answers)
        post_json(self.client, reverse('api_submit', args=[attempt.id]), {'answers': answers})
        attempt.refresh_from_db()
        return attempt

    def test_shape(self):
        qs = self.test.questions.all()
        self.assertEqual((qs.count(), sum(q.marks for q in qs)), (50, 100))
        for q in qs:
            q.full_clean()
        for kind in ['MCQ', 'MULT', 'FILL', 'TF', 'SCEN']:
            self.assertEqual(qs.filter(qtype=kind).count(), 10)

    def test_all_correct_is_100(self):
        self.assertEqual(self.submit().score, 100)

    def test_multiple_answer_partial_marks(self):
        m = list(self.test.questions.filter(qtype='MULT'))
        wrong = [i for i in range(4) if i not in m[2].answer][0]

        def change(a):
            a[str(m[0].id)] = m[0].answer[:1]                  # one right = 1/2
            a[str(m[1].id)] = [0, 1, 2, 3]                     # tick everything = 0
            a[str(m[2].id)] = [m[2].answer[0], wrong]          # one right one wrong = 0
            a[str(m[3].id)] = []                               # not answered = 0
        attempt = self.submit(change)
        self.assertEqual(attempt.score, 100 - 1 - 2 - 2 - 2)
        self.assertContains(self.client.get(reverse('exam_result', args=[attempt.id])), '1/2 marks')

    def test_answers_not_sent_to_browser(self):
        page = self.client.get(reverse('take_test', args=[self.test.id]))
        for row in page.context['questions']:
            self.assertNotIn('answer', row)
