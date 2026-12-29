from django.contrib import admin  # Admin site
from .models import ModelTest, Question, TestAssignment, ExamAttempt  # Exam models


class QuestionInline(admin.StackedInline):  # Edit questions inside the test page
    model = Question  # Inline model
    extra = 0  # No empty extra rows


@admin.register(ModelTest)  # Register ModelTest in admin
class ModelTestAdmin(admin.ModelAdmin):  # Admin options
    list_display = ('test_number', 'title', 'duration_minutes', 'total_marks', 'is_published', 'shuffle_questions', 'max_red_alerts', 'show_answers', 'auto_assign_new', 'need_approval')  # Columns
    list_filter = ('is_published',)  # Sidebar filter
    inlines = [QuestionInline]  # Show questions inside the test


@admin.register(ExamAttempt)  # Register ExamAttempt in admin
class ExamAttemptAdmin(admin.ModelAdmin):  # Admin options
    list_display = ('student', 'model_test', 'status', 'score', 'auto_submitted', 'started_at', 'submitted_at')  # Columns
    list_filter = ('status', 'auto_submitted')  # Sidebar filter


admin.site.register(TestAssignment)  # Assign tests to students in admin
