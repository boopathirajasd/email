from django.core.management.base import BaseCommand  # Base class for commands
from django.db import transaction  # All or nothing
from django.db.models import Max  # Highest test number

from accounts.models import User  # Users
from training.models import TrainingVideo  # Video model
from exams.models import ModelTest, Question, TestAssignment  # Exam models
from exams import assessment_bank as bank  # The questions

TITLE = '100 Mark Skill Assessment'


class Command(BaseCommand):  # python manage.py add_100_mark_test
    help = 'Adds the 100 mark test (MCQ, multiple answer, single line, true/false, scenario). Safe to run again.'

    def add_arguments(self, parser):
        parser.add_argument('--assign-all', action='store_true', help='Also assign the test to every existing student')

    @transaction.atomic
    def handle(self, *args, **options):
        test = ModelTest.objects.filter(title=TITLE).first()
        if test is None:
            video, _ = TrainingVideo.objects.get_or_create(title='Programming Instructions', defaults={'description': 'Read the rules before the test'})
            number = (ModelTest.objects.aggregate(n=Max('test_number'))['n'] or 0) + 1
            test = ModelTest.objects.create(test_number=number, title=TITLE, duration_minutes=60, total_marks=100, is_published=True, required_video=video)
            rows = [dict(section=0, qtype='MCQ', text=t, options=o, answer=a, explanation=e) for t, o, a, e in bank.MCQ]
            rows += [dict(section=3, qtype='MULT', text=t, options=o, answer=a, explanation=e) for t, o, a, e in bank.MULTI]
            rows += [dict(section=1, qtype='FILL', text=t, answer=a, explanation=e) for t, a, e in bank.SHORT]
            rows += [dict(section=4, qtype='TF', text=t, options=['True', 'False'], answer=0 if a else 1, explanation=e) for t, a, e in bank.TRUE_FALSE]
            rows += [dict(section=5, qtype='SCEN', text=t, options=o, answer=a, explanation=e) for t, o, a, e in bank.SCENARIO]
            for order, row in enumerate(rows, start=1):
                Question.objects.create(model_test=test, order=order, marks=2, **row)
        ModelTest.objects.filter(pk=test.pk).update(auto_assign_new=True)  # New students get this test and its email link
        if options['assign_all']:
            for student in User.objects.filter(role='STUDENT'):
                TestAssignment.objects.update_or_create(student=student, model_test=test, defaults={'is_active': True})
        self.stdout.write(self.style.SUCCESS(f'Ready: Test {test.test_number} - {TITLE} (50 questions, 100 marks)'))
