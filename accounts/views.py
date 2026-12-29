from django.shortcuts import render, redirect  # Show templates / redirect
from django.contrib.auth import authenticate, login, logout, get_user_model  # Auth helpers
from django.contrib import messages  # Flash messages
from django.contrib.auth.decorators import login_required  # Login protection
from django.core.cache import cache  # Counts failed logins (brute-force protection)

from django.utils.http import url_has_allowed_host_and_scheme  # Safe redirect check

from exams.emails import send_test_links  # Email with the test links
from .forms import StudentRegistrationForm, StudentProfileForm  # Registration and profile forms
from .decorators import role_required  # Role protection

from training.models import TrainingVideo  # Video model
from exams.models import ModelTest, TestAssignment, ExamAttempt  # Exam models
from security.models import SecurityIncident  # Incident model

User = get_user_model()  # The active user model
MAX_LOGIN_FAILS = 5  # Failed logins allowed before a temporary block
LOGIN_BLOCK_SECONDS = 15 * 60  # Block time (15 minutes)


def _fail_key(request, username):  # Cache key for the failed-login counter
    return f"login-fail:{request.META.get('REMOTE_ADDR', '')}:{username.lower()}"  # One counter per IP + username


def home(request):  # Home page /accounts/
    if request.user.is_authenticated:  # Already logged in?
        return redirect('dashboard')  # Go to dashboard
    return redirect('login')  # Otherwise go to login


def register_student(request):  # Student registration page
    if request.user.is_authenticated:  # Logged-in users cannot register again
        return redirect('dashboard')  # Go to dashboard
    if request.method == 'POST':  # Form submitted
        form = StudentRegistrationForm(request.POST)  # Fill form with submitted data
        if form.is_valid():  # All fields valid?
            student = form.save()  # Create the student account
            if send_test_links(request, student):
                messages.success(request, f'Account created. Your test link was sent to {student.email}.')
            else:
                messages.success(request, 'Account created. Please login. (The email with the test link was not sent.)')
            return redirect('login')  # Go to login page
        messages.error(request, 'Please correct the errors in the form.')  # Error message
    else:  # Page opened normally (GET)
        form = StudentRegistrationForm()  # Empty form
    return render(request, 'registration/register.html', {'form': form})  # Show the page


def login_view(request):  # Login page
    if request.user.is_authenticated:  # Already logged in?
        return redirect('dashboard')  # Go to dashboard
    if request.method == 'POST':  # Form submitted
        username = request.POST.get('username', '').strip()  # Read username
        password = request.POST.get('password', '')  # Read password
        key = _fail_key(request, username)  # Counter key for this IP + username
        if cache.get(key, 0) >= MAX_LOGIN_FAILS:  # Too many wrong passwords already?
            messages.error(request, 'Too many failed attempts. Please wait 15 minutes and try again.')  # Block message
            return render(request, 'registration/login.html')  # Show the login page again
        user = authenticate(request, username=username, password=password)  # Check credentials
        if user is not None:  # Valid credentials
            cache.delete(key)  # Reset the failed counter
            login(request, user)  # Start session
            messages.success(request, f'Welcome {user.display_name}!')  # Welcome message
            target = request.GET.get('next', '')  # Page asked for before login (the emailed link)
            if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
                return redirect(target)
            return redirect('dashboard')  # Go to role dashboard
        cache.set(key, cache.get(key, 0) + 1, LOGIN_BLOCK_SECONDS)  # Count this failure
        messages.error(request, 'Invalid username or password.')  # Error message
    return render(request, 'registration/login.html')  # Show the login page


@login_required  # Must be logged in
def logout_view(request):  # Logout (POST only for safety)
    if request.method == 'POST':  # Logout button pressed
        logout(request)  # End session
        messages.success(request, 'You have logged out successfully.')  # Message
        return redirect('login')  # Go to login
    return redirect('dashboard')  # GET requests do nothing


@login_required  # Must be logged in
def dashboard(request):  # Sends the user to the right dashboard
    user = request.user  # Current user
    if user.is_superuser or user.role == 'ADMIN':  # Admin?
        return redirect('admin_dashboard')  # Admin dashboard
    elif user.role == 'TRAINER':  # Trainer?
        return redirect('trainer_dashboard')  # Trainer dashboard
    elif user.role == 'STUDENT':  # Student?
        return redirect('student_dashboard')  # Student dashboard
    messages.error(request, 'Invalid user role.')  # Unknown role
    logout(request)  # Log out
    return redirect('login')  # Back to login


@role_required('ADMIN')  # Only ADMIN (or superuser)
def admin_dashboard(request):  # Admin dashboard
    context = {  # Numbers shown on the cards
        'total_students': User.objects.filter(role='STUDENT').count(),  # Students
        'total_trainers': User.objects.filter(role='TRAINER').count(),  # Trainers
        'total_videos': TrainingVideo.objects.count(),  # Videos
        'total_tests': ModelTest.objects.count(),  # Tests
        'published_tests': ModelTest.objects.filter(is_published=True).count(),  # Published tests
        'total_attempts': ExamAttempt.objects.count(),  # Attempts
        'pending_incidents': SecurityIncident.objects.filter(reviewed=False).exclude(attempt__status='SUBMITTED').count(),  # Pending incidents
    }  # End context
    return render(request, 'dashboards/admin_dashboard.html', context)  # Show page


@role_required('TRAINER')  # Only TRAINER
def trainer_dashboard(request):  # Trainer dashboard
    tests = ModelTest.objects.filter(is_published=True).select_related('required_video').order_by('test_number')  # Published tests
    context = {  # Data for the template
        'tests': tests,  # Test list
        'total_students': User.objects.filter(role='STUDENT').count(),  # Student count
        'total_tests': tests.count(),  # Test count
    }  # End context
    return render(request, 'dashboards/trainer_dashboard.html', context)  # Show page


@role_required('STUDENT')  # Only STUDENT
def student_dashboard(request):  # Student dashboard
    assignments = TestAssignment.objects.filter(  # Active assignments of this student
        student=request.user, is_active=True
    ).select_related('model_test', 'model_test__required_video').order_by('model_test__test_number')  # Sorted by test number
    published = assignments.filter(model_test__is_published=True)  # Only published tests
    attempts = {}  # Latest attempt of this student for every test
    for attempt in ExamAttempt.objects.filter(student=request.user).order_by('id'):  # Oldest first so the newest wins
        attempts[attempt.model_test_id] = attempt  # Remember the attempt
    rows = []  # Table rows: (assignment, attempt)
    for assignment in published:  # Loop over assigned tests
        rows.append((assignment, attempts.get(assignment.model_test_id)))  # Pair assignment with its attempt
    context = {  # Data for the template
        'rows': rows,  # Rows in the table (assignment + attempt)
        'profile_complete': request.user.profile_complete,  # Are all candidate details filled?
        'total_assigned': assignments.count(),  # All assigned tests
        'available_tests': published.count(),  # Published assigned tests
    }  # End context
    return render(request, 'dashboards/student_dashboard.html', context)  # Show page


@role_required('STUDENT')  # Only STUDENT
def student_profile(request):  # Candidate details page (must be complete before a test)
    if request.method == 'POST':  # Form submitted
        form = StudentProfileForm(request.POST, instance=request.user)  # Fill form with submitted data
        if form.is_valid():  # All fields valid?
            form.save()  # Save the details
            messages.success(request, 'Your candidate details were saved.')  # Success message
            return redirect('student_dashboard')  # Back to dashboard
        messages.error(request, 'Please correct the errors in the form.')  # Error message
    else:  # Page opened normally (GET)
        form = StudentProfileForm(instance=request.user)  # Form with current values
    return render(request, 'registration/profile.html', {'form': form})  # Show the page
