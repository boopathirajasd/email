from django.conf import settings  # To reach AUTH_USER_MODEL
from django.db import models  # Django model fields
from django.core.exceptions import ValidationError  # Form errors in admin
from .code_marking import rubric_error  # Rubric checker


class ModelTest(models.Model):  # One of the 100 model tests
    test_number = models.PositiveIntegerField(unique=True)  # Test number 1..100
    title = models.CharField(max_length=150)  # Test name
    duration_minutes = models.PositiveIntegerField(default=90)  # Exam duration
    total_marks = models.PositiveIntegerField(default=100)  # Total marks
    is_published = models.BooleanField(default=False)  # Visible to students only when True
    required_video = models.ForeignKey('training.TrainingVideo', on_delete=models.PROTECT)  # Video to finish first
    shuffle_questions = models.BooleanField(default=True, help_text='Each student gets the questions (and MCQ options) in a different order')  # Anti-copying option
    max_red_alerts = models.PositiveSmallIntegerField(default=5, help_text='Auto-submit the test after this many red alerts (0 = never auto-submit)')  # Security option
    show_answers = models.BooleanField(default=True, help_text='After submitting, show the student the correct answers of missed questions')  # Result option
    need_approval = models.BooleanField(default=True, help_text='Student can start only after the admin / trainer allows')  # Start permission
    auto_assign_new = models.BooleanField(default=False, help_text='Give this test automatically to every new student')  # New students

    def __str__(self):  # Text shown for this object
        return f'Test {self.test_number}: {self.title}'  # Example: Test 1: Model Test 1


class Question(models.Model):  # One question inside a model test
    MCQ, FILL, CODE, MULT, TF, SCEN = 'MCQ', 'FILL', 'CODE', 'MULT', 'TF', 'SCEN'  # Question types
    CHOICE_TYPES = (MCQ, MULT, TF, SCEN)  # Types answered by picking options
    TYPE_CHOICES = [(MCQ, 'Multiple choice'), (MULT, 'Multiple answer'), (FILL, 'Single line answer / fill in the blank'), (TF, 'True or false'), (SCEN, 'Scenario'), (CODE, 'Programming')]  # Types for admin
    model_test = models.ForeignKey(ModelTest, on_delete=models.CASCADE, related_name='questions')  # Parent test
    order = models.PositiveIntegerField(default=1)  # Position inside the test
    section = models.PositiveSmallIntegerField(default=0)  # 0 MCQ, 1 Single line, 2 Programming, 3 Multiple answer, 4 True/False, 5 Scenario
    qtype = models.CharField(max_length=4, choices=TYPE_CHOICES, default=MCQ)  # Question type
    text = models.TextField()  # The question text
    options = models.JSONField(default=list, blank=True)  # MCQ options (list of text)
    answer = models.JSONField(null=True, blank=True)  # MCQ/TF/SCEN: index | MULT: list of indexes | FILL: accepted words | CODE: sample program
    marks = models.PositiveIntegerField(default=1)  # Marks for this question
    explanation = models.TextField(blank=True)  # Shown after submission
    language = models.CharField(max_length=20, blank=True, help_text='Python, Java, C, C++, C#, JavaScript, SQL, HTML/CSS, PHP')  # Programming language
    rubric = models.JSONField(default=list, blank=True, help_text='Programming only. Example: [{"label": "Uses a loop", "marks": 5, "patterns": ["for|while"]}]. Empty = trainer marks by hand.')  # Partial-mark checkpoints

    def clean(self):  # Validate the rubric typed in admin
        message = rubric_error(self.rubric, self.marks or 0) if self.qtype == self.CODE else ''
        if message:
            raise ValidationError({'rubric': message})
        if self.qtype in self.CHOICE_TYPES:  # Options and answer must match
            count = len(self.options) if isinstance(self.options, list) else 0
            picks = self.answer if self.qtype == self.MULT else [self.answer]
            if not (isinstance(picks, list) and picks and all(type(i) is int and 0 <= i < count for i in picks) and len(set(picks)) == len(picks)):
                raise ValidationError({'answer': 'Use option numbers starting at 0. Multiple answer needs a list, example [0, 2].'})

    class Meta:  # Extra model options
        ordering = ['order']  # Always sorted by order

    def __str__(self):  # Text shown for this object
        return f'Q{self.order} ({self.qtype}) of {self.model_test}'  # Readable text


class TestAssignment(models.Model):  # A test assigned to a student
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)  # Which student
    model_test = models.ForeignKey(ModelTest, on_delete=models.CASCADE)  # Which test
    is_active = models.BooleanField(default=True)  # Assignment active?
    assigned_at = models.DateTimeField(auto_now_add=True)  # When assigned
    requested_at = models.DateTimeField(null=True, blank=True)  # Student opened the link and is waiting
    approved = models.BooleanField(default=False)  # Admin / trainer allowed the start

    class Meta:  # Extra model options
        unique_together = ('student', 'model_test')  # A test is assigned only once per student

    def __str__(self):  # Text shown for this object
        return f'{self.student} -> {self.model_test}'  # Example: ravi -> Test 1


class ExamAttempt(models.Model):  # One attempt of a test by a student
    IN_PROGRESS, LOCKED, SUBMITTED = 'IN_PROGRESS', 'LOCKED', 'SUBMITTED'  # Attempt states
    STATUS_CHOICES = [(IN_PROGRESS, 'In progress'), (LOCKED, 'Locked - waiting for permission'), (SUBMITTED, 'Submitted')]  # For admin
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)  # Which student
    model_test = models.ForeignKey(ModelTest, on_delete=models.CASCADE)  # Which test
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=IN_PROGRESS)  # Current state (LOCKED blocks the test)
    answers = models.JSONField(default=dict, blank=True)  # Saved answers {question_id: answer}
    seconds_left = models.PositiveIntegerField(default=0)  # Remaining time (timer is paused while locked)
    score = models.PositiveIntegerField(default=0)  # Total marks scored
    code_marks = models.JSONField(default=dict, blank=True)  # Programming marks {question_id: {awarded, checks, by, note}}
    deadline = models.DateTimeField(null=True, blank=True)  # Server clock end time while the test is running (None when paused / not started)
    declaration_at = models.DateTimeField(null=True, blank=True)  # When the student accepted the candidate declaration
    auto_submitted = models.BooleanField(default=False)  # True when submitted by time-over or too many red alerts
    submit_note = models.CharField(max_length=200, blank=True)  # Why it was auto-submitted
    started_at = models.DateTimeField(auto_now_add=True)  # Start time
    submitted_at = models.DateTimeField(null=True, blank=True)  # Submit time

    def __str__(self):  # Text shown for this object
        return f'{self.student} attempt on {self.model_test} [{self.status}]'  # Readable text
