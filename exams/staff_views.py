import csv  # Write CSV files
from django.shortcuts import render, redirect  # Page helpers
from django.http import HttpResponse  # Send a file to the browser
from django.views.decorators.http import require_POST  # Allow only POST
from django.contrib import messages  # Flash messages
from django.contrib.auth import get_user_model  # The active user model
from django.db.models import Q, Count, Sum  # Search, counting and totals
from django.utils import timezone  # Current time
from django.utils.http import urlencode  # Build query strings

from accounts.decorators import role_required  # Role protection
from accounts.forms import TrainerAddStudentForm  # New-student form
from .emails import send_test_links  # Email with the test links
from .models import ModelTest, TestAssignment, ExamAttempt  # Exam models

User = get_user_model()  # The active user model


def _safe(value):  # Protect CSV cells from spreadsheet formula injection
    text = '' if value is None else str(value)  # Convert to text
    return "'" + text if text[:1] in ('=', '+', '-', '@', '\t', '\r') else text  # Prefix dangerous cells


def _csv(filename, header, rows):  # Build a CSV download
    response = HttpResponse(content_type='text/csv')  # CSV response
    response['Content-Disposition'] = f'attachment; filename="{filename}"'  # Download name
    writer = csv.writer(response)  # CSV writer
    writer.writerow(header)  # Header row
    for row in rows:  # Loop over data rows
        writer.writerow([_safe(cell) for cell in row])  # Write a safe row
    return response  # Send the file


def _attempts_for_test(test):  # Latest attempt of every student for one test: {student_id: attempt}
    latest = {}  # Result dict
    if test is None:  # No test selected
        return latest  # Empty
    for attempt in ExamAttempt.objects.filter(model_test=test).order_by('id'):  # Oldest first so the newest wins
        latest[attempt.student_id] = attempt  # Remember the attempt
    return latest  # Return dict


def _status_label(assigned, attempt):  # Text shown in the status column
    if attempt is not None:  # Student already started
        return {'IN_PROGRESS': 'In progress', 'LOCKED': 'RED ALERT - locked', 'SUBMITTED': 'Submitted'}[attempt.status]  # By status
    return 'Assigned - not started' if assigned else 'Not assigned'  # No attempt yet


def _student_rows(request):  # Students matching the search / batch / test filters
    test = ModelTest.objects.filter(id=request.GET.get('test') or 0).first()  # Selected test (or None)
    students = User.objects.filter(role='STUDENT').order_by('first_name', 'username')  # All students
    query = request.GET.get('q', '').strip()  # Search text
    batch = request.GET.get('batch', '').strip()  # Batch filter
    if query:  # Search box used
        students = students.filter(Q(username__icontains=query) | Q(first_name__icontains=query) | Q(register_number__icontains=query) | Q(college__icontains=query) | Q(email__icontains=query))  # Match any detail
    if batch:  # Batch filter used
        students = students.filter(batch=batch)  # Only this batch
    assigned = set(TestAssignment.objects.filter(model_test=test, is_active=True).values_list('student_id', flat=True)) if test else set()  # Assigned student ids
    attempts = _attempts_for_test(test)  # Latest attempts
    only_assigned = request.GET.get('only') == 'assigned' and test is not None  # Show only attendees of the test?
    rows = []  # Result rows
    for student in students:  # Loop over students
        is_assigned = student.id in assigned  # Assigned to the selected test?
        if only_assigned and not is_assigned:  # Hide others
            continue  # Skip
        attempt = attempts.get(student.id)  # Their attempt (if any)
        rows.append({'student': student, 'assigned': is_assigned, 'attempt': attempt, 'status': _status_label(is_assigned, attempt)})  # One row
    return test, rows, query, batch  # Everything the page needs


@role_required('TRAINER', 'ADMIN')  # Trainer or Admin
def attendees(request):  # Student details + who attends which test
    if request.method == 'POST':  # Assign / unassign button pressed
        test = ModelTest.objects.filter(id=request.POST.get('test') or 0).first()  # Selected test
        ids = request.POST.getlist('students')  # Ticked students
        action = request.POST.get('action')  # assign or unassign
        students = User.objects.filter(role='STUDENT', id__in=[i for i in ids if i.isdigit()])  # Only real students
        if test is None or not students:  # Nothing to do
            messages.error(request, 'Select a test and at least one student.')  # Message
        elif action == 'assign':  # Add students to the test
            added = 0  # Counter
            for student in students:  # Loop over students
                obj, created = TestAssignment.objects.get_or_create(student=student, model_test=test)  # Create assignment
                if created or not obj.is_active:  # New or switched off
                    obj.is_active = True  # Switch on
                    obj.save(update_fields=['is_active'])  # Write to database
                    added += 1  # Count it
            messages.success(request, f'{added} student(s) can now attend {test.title}.')  # Message
        elif action == 'unassign':  # Remove students from the test
            removed = kept = 0  # Counters
            for student in students:  # Loop over students
                if ExamAttempt.objects.filter(student=student, model_test=test).exists():  # They already started: keep the record
                    kept += 1  # Count it
                else:  # Not started: safe to remove
                    removed += TestAssignment.objects.filter(student=student, model_test=test, is_active=True).update(is_active=False, approved=False, requested_at=None)  # Switch off
            messages.success(request, f'{removed} student(s) removed from {test.title}.' + (f' {kept} already started and were kept.' if kept else ''))  # Message
        keep = {k: request.POST.get(k, '') for k in ('test', 'q', 'batch', 'only') if request.POST.get(k)}  # Keep the filters
        return redirect(f"{request.path}?{urlencode(keep)}" if keep else request.path)  # Back to the roster
    test, rows, query, batch = _student_rows(request)  # Filtered rows
    context = {'tests': ModelTest.objects.order_by('test_number'), 'test': test, 'rows': rows, 'q': query, 'batch': batch,  # Template data
               'batches': User.objects.filter(role='STUDENT').exclude(batch='').values_list('batch', flat=True).distinct().order_by('batch'),  # Batch list
               'only': request.GET.get('only') == 'assigned', 'export_query': urlencode({k: v for k, v in request.GET.items() if v})}  # Filter state
    return render(request, 'exams/attendees.html', context)  # Show page


@role_required('TRAINER', 'ADMIN')  # Trainer or Admin
def attendees_export(request):  # Download the roster as CSV
    test, rows, _, _ = _student_rows(request)  # Filtered rows
    header = ['Full name', 'Username', 'Register number', 'College', 'Department', 'Batch', 'Phone', 'Email', 'Location', 'Qualification', 'Test', 'Status']  # Columns
    data = [[r['student'].display_name, r['student'].username, r['student'].register_number, r['student'].college, r['student'].department, r['student'].batch,
             r['student'].phone, r['student'].email, r['student'].location, r['student'].qualification, test.title if test else '', r['status']] for r in rows]  # Rows
    return _csv('students.csv', header, data)  # Send file


def _result_rows(request):  # Submitted attempts matching the filters
    attempts = ExamAttempt.objects.filter(status=ExamAttempt.SUBMITTED).select_related('student', 'model_test').annotate(alerts=Count('incidents')).order_by('-submitted_at')  # Finished attempts
    test = ModelTest.objects.filter(id=request.GET.get('test') or 0).first()  # Selected test
    if test:  # Test filter used
        attempts = attempts.filter(model_test=test)  # Only this test
    query = request.GET.get('q', '').strip()  # Search text
    if query:  # Search box used
        attempts = attempts.filter(Q(student__username__icontains=query) | Q(student__first_name__icontains=query) | Q(student__register_number__icontains=query))  # Match student
    totals = dict(ModelTest.objects.annotate(t=Sum('questions__marks')).values_list('id', 't'))  # Total marks per test
    rows = []  # Result rows
    for a in attempts:  # Loop over attempts
        total = totals.get(a.model_test_id) or 0  # Total marks of the test
        rows.append({'attempt': a, 'total': total, 'percent': round(a.score / total * 100) if total else 0})  # One row
    return test, rows, query  # Everything the page needs


@role_required('TRAINER', 'ADMIN')  # Trainer or Admin
def results_list(request):  # All submitted tests with scores
    test, rows, query = _result_rows(request)  # Filtered rows
    context = {'tests': ModelTest.objects.order_by('test_number'), 'test': test, 'rows': rows, 'q': query,  # Template data
               'export_query': urlencode({k: v for k, v in request.GET.items() if v})}  # Filter state for the export link
    return render(request, 'exams/results_list.html', context)  # Show page


@role_required('TRAINER', 'ADMIN')  # Trainer or Admin
def results_export(request):  # Download the results as CSV
    _, rows, _ = _result_rows(request)  # Filtered rows
    header = ['Full name', 'Register number', 'Batch', 'Test', 'Score', 'Total', 'Percent', 'Red alerts', 'Auto submitted', 'Note', 'Submitted at']  # Columns
    data = [[r['attempt'].student.display_name, r['attempt'].student.register_number, r['attempt'].student.batch, r['attempt'].model_test.title, r['attempt'].score,
             r['total'], r['percent'], r['attempt'].alerts, 'Yes' if r['attempt'].auto_submitted else 'No', r['attempt'].submit_note,
             timezone.localtime(r['attempt'].submitted_at).strftime('%Y-%m-%d %H:%M')] for r in rows]  # Rows
    return _csv('results.csv', header, data)  # Send file


@role_required('TRAINER', 'ADMIN')  # Trainer or Admin
def add_student(request):  # Create a new student and assign tests in one step
    form = TrainerAddStudentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        student = form.save()  # Auto-assign tests are added by the signal
        for test in form.cleaned_data['tests']:
            TestAssignment.objects.update_or_create(student=student, model_test=test, defaults={'is_active': True})
        count = TestAssignment.objects.filter(student=student, is_active=True).count()
        sent = send_test_links(request, student)
        messages.success(request, f'Student "{student.username}" created with {count} test(s). ' + ('Test link emailed.' if sent else 'No email was sent.'))
        return redirect('add_student')
    return render(request, 'exams/add_student.html', {'form': form})


@role_required('TRAINER', 'ADMIN')  # Trainer or Admin
def assign_center(request):  # Many tests -> many students, and auto-assign settings
    tests = ModelTest.objects.order_by('test_number')
    if request.method == 'POST':
        test_ids = [i for i in request.POST.getlist('tests') if i.isdecimal()]
        if request.POST.get('action') == 'auto':  # Save the "new students get this" ticks
            ids = [i for i in request.POST.getlist('auto') if i.isdecimal()]
            ModelTest.objects.filter(id__in=ids).update(auto_assign_new=True)
            ModelTest.objects.exclude(id__in=ids).update(auto_assign_new=False)
            messages.success(request, 'Saved. New students will get the ticked tests automatically.')
        else:
            students = list(User.objects.filter(role='STUDENT', id__in=[i for i in request.POST.getlist('students') if i.isdecimal()]))
            chosen = list(tests.filter(id__in=test_ids))
            if not students or not chosen:
                messages.error(request, 'Tick at least one test and one student.')
            else:
                for student in students:
                    for test in chosen:
                        TestAssignment.objects.update_or_create(student=student, model_test=test, defaults={'is_active': True})
                sent = sum(send_test_links(request, s) for s in students)
                messages.success(request, f'{len(chosen)} test(s) assigned to {len(students)} student(s). Emails sent: {sent}.')
        return redirect('assign_center')
    students = User.objects.filter(role='STUDENT').annotate(assigned=Count('testassignment', filter=Q(testassignment__is_active=True))).order_by('assigned', '-date_joined')
    return render(request, 'exams/assign.html', {'tests': tests, 'students': students})
