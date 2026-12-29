from django.core.management.base import BaseCommand  # Base class for commands
from django.db import transaction  # All or nothing
from django.db.models import Max  # Highest test number

from accounts.models import User  # Users
from training.models import TrainingVideo  # Video model
from exams.models import ModelTest, Question, TestAssignment  # Exam models
from exams.question_bank import BANK  # The questions


class Command(BaseCommand):  # python manage.py add_language_tests
    help = 'Adds one test per programming language. Never changes users or passwords. Safe to run again.'

    def add_arguments(self, parser):  # Command options
        parser.add_argument('--assign-all', action='store_true', help='Also assign the language tests to every existing student')

    @transaction.atomic
    def handle(self, *args, **options):  # Runs the command
        video, _ = TrainingVideo.objects.get_or_create(title='Programming Instructions', defaults={'description': 'Read the rules before the test'})
        tests = []  # Language tests
        for language, data in BANK.items():  # One test per language
            title = f'{language} Programming Test'  # Test name
            test = ModelTest.objects.filter(title=title).first()  # Already added?
            if test is None:  # Create it
                number = (ModelTest.objects.aggregate(n=Max('test_number'))['n'] or 0) + 1  # Next free number
                marks = len(data['MCQ']) + len(data['FILL']) + 5 * len(data['CODE'])  # Total marks
                test = ModelTest.objects.create(test_number=number, title=title, duration_minutes=30, total_marks=marks, is_published=True, required_video=video)
                rows = [dict(section=0, qtype='MCQ', text=t, options=o, answer=a, marks=1, explanation=e) for t, o, a, e in data['MCQ']]
                rows += [dict(section=1, qtype='FILL', text=t, answer=a, marks=1, explanation=e) for t, a, e in data['FILL']]
                rows += [dict(section=2, qtype='CODE', text=t, answer=s, marks=5, explanation=e, rubric=r) for t, s, e, r in data['CODE']]
                for order, row in enumerate(rows, start=1):  # Save questions
                    Question.objects.create(model_test=test, order=order, language=language, **row)
                self.stdout.write(f'Added: Test {number} - {title}')
            tests.append(test)
            for text, _sample, _why, rubric in data['CODE']:  # Give older copies of the same question a rubric
                Question.objects.filter(qtype='CODE', text=text, marks=5, rubric=[]).update(rubric=rubric, language=language)
        if options['assign_all']:  # Assign to every student
            for student in User.objects.filter(role='STUDENT'):
                for test in tests:
                    TestAssignment.objects.get_or_create(student=student, model_test=test)
        self.stdout.write(self.style.SUCCESS(f'{len(tests)} language tests are ready.'))
