import json  # Read JSON sent by the browser
import random  # Shuffle questions / options per student
from datetime import timedelta  # Time arithmetic for the server-side timer
from django.shortcuts import render, redirect, get_object_or_404  # Page helpers
from django.http import JsonResponse  # Send JSON back to the browser
from django.views.decorators.http import require_POST, require_GET  # Allow only POST / GET
from django.core.exceptions import PermissionDenied  # HTTP 403
from django.contrib import messages  # Flash messages
from django.urls import reverse  # Build URLs in Python
from django.utils import timezone  # Current time

from accounts.decorators import role_required  # Role protection
from security.models import SecurityIncident  # Red alert records
from .models import TestAssignment, ExamAttempt  # Exam models
from .code_marking import mark_code  # Partial marks for programs

SECTION_ORDER = [0, 3, 1, 4, 5, 2]  # MCQ, Multiple answer, Single line, True/False, Scenario, Programming
LATE_GRACE_SECONDS = 60  # Answers that arrive later than this after the deadline are ignored


def _body(request):  # Read data sent by fetch() (JSON) or sendBeacon() (form)
    if request.content_type == 'application/json':  # fetch() sends JSON
        try:  # Try to parse
            return json.loads(request.body or b'{}')  # Return dict
        except ValueError:  # Broken JSON
            return {}  # Treat as empty
    data = request.POST.dict()  # sendBeacon sends form data
    try:  # The answers field is a JSON string
        data['answers'] = json.loads(data.get('answers') or '{}')  # Convert to dict
    except ValueError:  # Broken JSON
        data['answers'] = {}  # Treat as empty
    return data  # Return dict


def _clean_answers(raw, attempt):  # Keep only valid answers for this test
    valid_ids = {str(i) for i in attempt.model_test.questions.values_list('id', flat=True)}  # Allowed question ids
    clean = {}  # Result dict
    if isinstance(raw, dict):  # Must be a dict
        for key, value in raw.items():  # Loop over answers
            if str(key) in valid_ids and isinstance(value, list):  # Multiple answer: list of option numbers
                clean[str(key)] = sorted({v for v in value if type(v) is int and 0 <= v < 50})
            elif str(key) in valid_ids and isinstance(value, (int, str)):  # Valid id and simple value
                clean[str(key)] = value if isinstance(value, int) else value[:5000]  # Limit text length
    return clean  # Return cleaned answers


def _blank(value):  # True when an answer is empty
    return value is None or value == [] or str(value).strip() == ''  # None, nothing ticked or only spaces


def _norm(text):  # Normalise text for fill-in-the-blank checking
    return ' '.join(str(text or '').strip().lower().split())  # Lower case, single spaces


def _ordered_questions(attempt):  # Questions in the order THIS student sees them
    questions = list(attempt.model_test.questions.all())  # All questions of the test
    rng = random.Random(attempt.id)  # Same attempt always gives the same order
    groups = {}  # Questions grouped by section
    for q in questions:  # Loop over questions
        groups.setdefault(q.section, []).append(q)  # Add to its section group
    ordered = []  # Final order
    for section in sorted(groups, key=lambda n: SECTION_ORDER.index(n) if n in SECTION_ORDER else n + 10):  # Fixed section order
        if attempt.model_test.shuffle_questions:  # Shuffle option is ON
            rng.shuffle(groups[section])  # Shuffle inside the section
        ordered.extend(groups[section])  # Add to the final list
    return ordered  # Return the list


def _option_order(attempt, q):  # Order in which the MCQ options are shown to this student
    order = list(range(len(q.options)))  # 0,1,2,3...
    if attempt.model_test.shuffle_questions and q.qtype != 'TF':  # True always stays above False
        random.Random(f'{attempt.id}-{q.id}').shuffle(order)  # Same attempt + question gives the same order
    return order  # List of ORIGINAL option numbers in display order


def _index(value):  # Convert an MCQ answer to an option number (or None)
    if isinstance(value, bool):  # True/False are not valid answers
        return None  # Invalid
    try:  # Try to convert
        return int(value)  # Option number
    except (TypeError, ValueError):  # Empty or text
        return None  # Invalid


def _remaining(attempt):  # Seconds left according to the SERVER clock
    if attempt.deadline is not None:  # Timer is running
        return max(0, int((attempt.deadline - timezone.now()).total_seconds()))  # Deadline minus now
    return attempt.seconds_left  # Timer is paused / not started


def _expired(attempt):  # True when the deadline passed more than the grace time ago
    return attempt.deadline is not None and timezone.now() > attempt.deadline + timedelta(seconds=LATE_GRACE_SECONDS)  # Too late


def _grade(attempt):  # Grade an attempt on the SERVER (answers never reach the browser before submit)
    auto = correct = partial = wrong = unanswered = pending = 0  # Counters
    review = []  # Answer review list
    total = 0  # Total marks
    for number, q in enumerate(_ordered_questions(attempt), start=1):  # Loop in the order the student saw
        total += q.marks  # Add to total
        given = attempt.answers.get(str(q.id))  # Student's answer
        item = {'id': q.id, 'language': q.language, 'checks': [], 'note': '', 'by': '', 'no': number, 'q': q.text, 'type': q.qtype, 'marks': q.marks, 'awarded': 0, 'explain': q.explanation, 'model_answer': ''}  # Review row
        if q.qtype == 'MULT':  # Multiple answer (partial marks)
            picked = {i for i in given if type(i) is int and 0 <= i < len(q.options)} if isinstance(given, list) else set()
            answer = set(q.answer)
            if not picked:
                given = None
            item['your'] = ', '.join(q.options[i] for i in sorted(picked)) or 'Not answered'
            item['correct_answer'] = ', '.join(q.options[i] for i in sorted(answer))
            net = max(0, len(picked & answer) - len(picked - answer))  # A wrong tick cancels a right tick
            part = q.marks * net // len(answer)  # Share of the marks
            ok = picked == answer
        elif q.qtype in ('MCQ', 'TF', 'SCEN'):  # One correct option
            chosen = _index(given)  # Option number chosen
            valid = chosen is not None and 0 <= chosen < len(q.options)  # Is it a real option?
            if not valid:  # Invalid or empty
                given = None  # Treat as not answered
            item['your'] = q.options[chosen] if valid else 'Not answered'  # Chosen option text
            item['correct_answer'] = q.options[int(q.answer)]  # Right option text
            ok = valid and chosen == int(q.answer)  # Is it right?
        elif q.qtype == 'FILL':  # Fill in the blank
            item['your'] = 'Not answered' if _blank(given) else str(given)  # Typed text
            item['correct_answer'] = ' / '.join(str(a) for a in q.answer)  # All accepted answers
            ok = not _blank(given) and _norm(given) in [_norm(a) for a in q.answer]  # Is it right?
        else:  # Programming (rubric or trainer marks)
            item['your'] = 'Not answered' if _blank(given) else str(given)  # Program text
            item['correct_answer'] = ''  # No single right answer
            item['model_answer'] = q.answer if isinstance(q.answer, str) else ''  # Sample solution
            ok = None  # No marks decided yet
            entry = (attempt.code_marks or {}).get(str(q.id))  # Saved partial marks
            if entry:
                item.update(checks=entry.get('checks', []), note=entry.get('note', ''), by=entry.get('by', ''))
        if _blank(given):  # Empty answer
            unanswered += 1  # Count unanswered
            item['status'] = 'unanswered'  # Status label
        elif q.qtype == 'CODE' and item['by']:  # Programming with marks
            got = max(0, min(q.marks, int(attempt.code_marks[str(q.id)]['awarded'])))  # Stay inside 0..marks
            auto += got
            item['awarded'] = got
            item['status'] = 'correct' if got == q.marks else 'partial' if got else 'wrong'
            correct += item['status'] == 'correct'
            partial += item['status'] == 'partial'
            wrong += item['status'] == 'wrong'
        elif ok is None:  # Programming answer without rubric
            pending += q.marks  # Marks waiting for instructor
            item['status'] = 'pending'  # Status label
        elif not ok and q.qtype == 'MULT' and part:  # Some of the right options
            auto += part; partial += 1
            item['awarded'] = part
            item['status'] = 'partial'
        elif ok:  # Correct
            auto += q.marks; correct += 1  # Add marks
            item['awarded'] = q.marks  # Marks earned
            item['status'] = 'correct'  # Status label
        else:  # Wrong
            wrong += 1  # Count wrong
            item['status'] = 'wrong'  # Status label
        review.append(item)  # Add row
    return {'score': auto, 'total': total, 'correct': correct, 'partial': partial, 'wrong': wrong, 'unanswered': unanswered, 'pending': pending, 'review': review}  # Result


def _finalize(attempt, auto=False, note=''):  # Submit + grade an attempt (used by submit, time-over and red-alert limit)
    if attempt.status == ExamAttempt.SUBMITTED:  # Already finished
        return attempt  # Nothing to do
    attempt.seconds_left = _remaining(attempt)  # Freeze the time left
    attempt.deadline = None  # Timer stops
    marks = {}  # Partial marks of the programming answers
    for q in attempt.model_test.questions.all():
        given = attempt.answers.get(str(q.id))
        if q.qtype == 'CODE' and q.rubric and not _blank(given):
            marks[str(q.id)] = mark_code(given, q.rubric, q.language, q.marks)
    attempt.code_marks = marks
    attempt.score = _grade(attempt)['score']  # Total marks scored
    attempt.status = ExamAttempt.SUBMITTED  # Mark submitted
    attempt.submitted_at = timezone.now()  # Submit time
    attempt.auto_submitted = auto  # Was it automatic?
    attempt.submit_note = note[:200]  # Reason
    attempt.save()  # Write to database
    return attempt  # Return the finished attempt


def _pause(attempt, reason, answers=None):  # RED ALERT: lock the test, freeze the timer, record the incident
    if attempt.status != ExamAttempt.IN_PROGRESS:  # Only a running test can be locked
        return attempt  # Nothing to do
    attempt.seconds_left = _remaining(attempt)  # Freeze the time left (server clock)
    attempt.deadline = None  # Timer stops
    if answers:  # Latest answers sent by the browser
        attempt.answers = answers  # Keep them
    attempt.status = ExamAttempt.LOCKED  # LOCK the test on the server
    attempt.save(update_fields=['answers', 'seconds_left', 'deadline', 'status'])  # Write to database
    SecurityIncident.objects.create(student=attempt.student, attempt=attempt, description=reason[:300])  # Red alert record
    limit = attempt.model_test.max_red_alerts  # Allowed number of red alerts (0 = unlimited)
    if limit and attempt.incidents.count() >= limit:  # Too many red alerts?
        _finalize(attempt, auto=True, note=f'Auto-submitted after {limit} red alerts.')  # Submit automatically
    return attempt  # Return the attempt


@role_required('STUDENT')  # Only students
def take_test(request, test_id):  # Secure exam page
    assignment = TestAssignment.objects.filter(  # Student must be assigned and test published
        student=request.user, model_test_id=test_id, is_active=True, model_test__is_published=True
    ).select_related('model_test').first()  # Get the assignment
    if assignment is None:  # Not allowed
        raise PermissionDenied('This test is not assigned to you.')  # 403
    if not request.user.profile_complete:  # Candidate details must be complete first
        messages.error(request, 'Please complete your candidate details before taking a test.')  # Message
        return redirect('student_profile')  # Go to the details form
    test = assignment.model_test  # The test
    if not test.questions.exists():  # No questions yet
        messages.error(request, 'This test has no questions yet.')  # Message
        return redirect('student_dashboard')  # Back to dashboard
    attempt = ExamAttempt.objects.filter(student=request.user, model_test=test).order_by('-id').first()  # Latest attempt
    if attempt is None and test.need_approval and not assignment.approved:  # Wait for permission before the first start
        if assignment.requested_at is None:
            assignment.requested_at = timezone.now()
            assignment.save(update_fields=['requested_at'])
        return render(request, 'exams/waiting.html', {'test': test, 'assignment': assignment})
    if attempt is None:  # First time
        attempt = ExamAttempt.objects.create(student=request.user, model_test=test, seconds_left=test.duration_minutes * 60)  # Create attempt
    if attempt.status == ExamAttempt.SUBMITTED:  # Already finished
        return redirect('exam_result', attempt_id=attempt.id)  # Show the result page
    if attempt.status == ExamAttempt.IN_PROGRESS and attempt.deadline is not None:  # Timer was running and the page was lost (crash, second tab, closed browser)
        if _remaining(attempt) <= 0:  # Time already over
            _finalize(attempt, auto=True, note='Time is over.')  # Submit automatically
            return redirect('exam_result', attempt_id=attempt.id)  # Show the result page
        _pause(attempt, 'The test page was closed, crashed or opened in another window.')  # RED ALERT
        attempt.refresh_from_db()  # Reload the new state
        if attempt.status == ExamAttempt.SUBMITTED:  # Red-alert limit reached
            return redirect('exam_result', attempt_id=attempt.id)  # Show the result page
    last = attempt.incidents.filter(reviewed=False).order_by('-id').first()  # Pending red alert (if any)
    payload = []  # Questions WITHOUT answers, in this student's order
    for q in _ordered_questions(attempt):  # Loop over questions
        opts = [{'i': i, 't': q.options[i]} for i in _option_order(attempt, q)] if q.qtype in q.CHOICE_TYPES else []  # Options with original numbers
        payload.append({'id': q.id, 'language': q.language, 'section': q.section, 'type': q.qtype, 'q': q.text, 'opts': opts, 'marks': q.marks})  # One question
    state = {'status': attempt.status, 'secondsLeft': attempt.seconds_left, 'answers': attempt.answers, 'reason': last.description if last else '', 'needsDeclaration': attempt.declaration_at is None}  # Initial state
    context = {'test': test, 'attempt': attempt, 'questions': payload, 'state': state, 'total_questions': len(payload), 'candidate': request.user}  # Template data
    return render(request, 'exams/take_test.html', context)  # Show page


def _own_attempt(request, attempt_id):  # Get an attempt that belongs to the logged-in student
    return get_object_or_404(ExamAttempt, id=attempt_id, student=request.user)  # 404 when not theirs


def _closed(attempt, status=403):  # JSON reply for a finished / locked attempt
    return JsonResponse({'ok': False, 'status': attempt.status}, status=status)  # Refuse


@role_required('STUDENT')  # Only students
@require_GET  # GET only
def api_state(request, attempt_id):  # Student's page asks: am I still locked?
    attempt = _own_attempt(request, attempt_id)  # Own attempt
    last = attempt.incidents.filter(reviewed=False).order_by('-id').first()  # Pending alert
    return JsonResponse({'status': attempt.status, 'seconds_left': _remaining(attempt), 'reason': last.description if last else ''})  # Reply


@role_required('STUDENT')  # Only students
@require_POST  # POST only
def api_start(request, attempt_id):  # Student clicked "start" / "resume": start the SERVER timer
    attempt = _own_attempt(request, attempt_id)  # Own attempt
    if attempt.status != ExamAttempt.IN_PROGRESS:  # Locked or submitted
        return _closed(attempt)  # Refuse
    if not request.user.profile_complete:  # Candidate details missing
        return JsonResponse({'ok': False, 'error': 'Complete your candidate details first.'}, status=403)  # Refuse
    data = _body(request)  # Read data
    if attempt.declaration_at is None:  # First start: declaration is required
        if not data.get('declaration'):  # Not accepted
            return JsonResponse({'ok': False, 'error': 'Please accept the declaration.'}, status=400)  # Refuse
        attempt.declaration_at = timezone.now()  # Remember when it was accepted
    if attempt.deadline is None:  # Timer not running yet
        if attempt.seconds_left <= 0:  # No time left
            _finalize(attempt, auto=True, note='Time is over.')  # Submit automatically
            return _closed(attempt)  # Tell the browser
        attempt.deadline = timezone.now() + timedelta(seconds=attempt.seconds_left)  # Server end time
    attempt.save(update_fields=['deadline', 'declaration_at'])  # Write to database
    return JsonResponse({'ok': True, 'seconds_left': _remaining(attempt)})  # Reply with the server time


@role_required('STUDENT')  # Only students
@require_POST  # POST only
def api_save(request, attempt_id):  # Autosave answers (time is taken from the SERVER clock)
    attempt = _own_attempt(request, attempt_id)  # Own attempt
    if attempt.status != ExamAttempt.IN_PROGRESS or attempt.deadline is None:  # Locked, submitted or not started
        return _closed(attempt)  # Refuse
    if _expired(attempt):  # Too late
        _finalize(attempt, auto=True, note='Time is over.')  # Submit what was saved
        return _closed(attempt)  # Tell the browser
    data = _body(request)  # Read data
    attempt.answers = _clean_answers(data.get('answers'), attempt)  # Save answers
    attempt.save(update_fields=['answers'])  # Write to database
    return JsonResponse({'ok': True, 'status': attempt.status, 'seconds_left': _remaining(attempt)})  # Reply with the server time


@role_required('STUDENT')  # Only students
@require_POST  # POST only
def api_violation(request, attempt_id):  # RED ALERT: lock the test
    attempt = _own_attempt(request, attempt_id)  # Own attempt
    if attempt.status == ExamAttempt.IN_PROGRESS:  # Only lock a running test
        if _expired(attempt):  # Time already over
            _finalize(attempt, auto=True, note='Time is over.')  # Submit what was saved
        else:  # Normal red alert
            data = _body(request)  # Read data
            reason = str(data.get('reason') or 'Rule violation')  # Reason text
            _pause(attempt, reason, _clean_answers(data.get('answers'), attempt))  # Lock the test
        attempt.refresh_from_db()  # Reload the new state
    return JsonResponse({'ok': True, 'status': attempt.status})  # Reply


@role_required('STUDENT')  # Only students
@require_POST  # POST only
def api_submit(request, attempt_id):  # Submit and grade
    attempt = _own_attempt(request, attempt_id)  # Own attempt
    if attempt.status != ExamAttempt.IN_PROGRESS or attempt.deadline is None:  # Locked, submitted or not started
        return JsonResponse({'ok': False, 'error': 'Test is locked or not started.', 'status': attempt.status}, status=403)  # Refuse
    late = _expired(attempt)  # Arrived after the deadline + grace time?
    if not late:  # In time: take the final answers sent by the browser
        attempt.answers = _clean_answers(_body(request).get('answers'), attempt)  # Final answers
    over = timezone.now() >= attempt.deadline  # Time ran out?
    _finalize(attempt, auto=over, note='Time is over.' if over else '')  # Grade on the server
    return JsonResponse({'ok': True, 'status': attempt.status, 'result_url': reverse('exam_result', args=[attempt.id])})  # Reply with the result page address


@role_required('STUDENT', 'TRAINER', 'ADMIN')  # Students (own result) and staff (any result)
def result_view(request, attempt_id):  # Result page with the answers of missed questions
    attempt = get_object_or_404(ExamAttempt.objects.select_related('student', 'model_test'), id=attempt_id)  # The attempt
    is_staff = request.user.role in ('TRAINER', 'ADMIN') or request.user.is_superuser  # Trainer / admin?
    if not is_staff and attempt.student_id != request.user.id:  # A student opening someone else's result
        raise PermissionDenied('This result belongs to another student.')  # 403
    if attempt.status != ExamAttempt.SUBMITTED:  # Not finished yet
        messages.error(request, 'The result is available only after the test is submitted.')  # Message
        return redirect('results_list' if is_staff else 'student_dashboard')  # Go back
    result = _grade(attempt)  # Re-grade from the saved answers
    show_answers = is_staff or attempt.model_test.show_answers  # May this viewer see the correct answers?
    if not show_answers:  # Hide answers on the server (never send them to the browser)
        for item in result['review']:  # Loop over rows
            item['correct_answer'] = item['model_answer'] = item['explain'] = ''  # Remove answers
            item['checks'] = []  # Checkpoint names would reveal the answer
    missed = [i for i in result['review'] if i['status'] in ('wrong', 'unanswered', 'partial')]  # Lost some or all marks
    right = [i for i in result['review'] if i['status'] == 'correct']  # Correct
    waiting = [i for i in result['review'] if i['status'] == 'pending']  # Programs waiting for the instructor
    used = max(0, attempt.model_test.duration_minutes * 60 - attempt.seconds_left)  # Seconds used
    context = {'attempt': attempt, 'test': attempt.model_test, 'candidate': attempt.student, 'result': result,  # Template data
               'percent': round(result['score'] / result['total'] * 100) if result['total'] else 0,  # Percentage
               'missed': missed, 'right': right, 'waiting': waiting, 'show_answers': show_answers, 'is_staff': is_staff,  # Groups
               'alerts': attempt.incidents.count(), 'time_used': f'{used // 60:02d}:{used % 60:02d}'}  # Extra numbers
    return render(request, 'exams/result.html', context)  # Show page


@role_required('TRAINER', 'ADMIN')  # Trainer or Admin
def proctor_panel(request):  # Live proctoring page
    return render(request, 'exams/proctor.html')  # Show page (data loads by JavaScript)


@role_required('TRAINER', 'ADMIN')  # Trainer or Admin
@require_GET  # GET only
def proctor_live(request):  # Live list of running / locked attempts
    attempts = ExamAttempt.objects.exclude(status=ExamAttempt.SUBMITTED).select_related('student', 'model_test')  # Not finished
    rows = []  # Result rows
    for a in attempts:  # Loop over attempts
        inc = a.incidents.filter(reviewed=False).order_by('-id').first()  # Pending alert
        rows.append({'attempt_id': a.id, 'student': a.student.username, 'test': a.model_test.title, 'status': a.status,
                     'seconds_left': _remaining(a), 'incident_id': inc.id if inc else None,
                     'reason': inc.description if inc else '', 'when': inc.created_at.strftime('%H:%M:%S') if inc else ''})  # Row
    rows.sort(key=lambda r: (r['status'] != ExamAttempt.LOCKED, r['student']))  # Locked students first
    return JsonResponse({'rows': rows})  # Reply


@role_required('TRAINER', 'ADMIN')  # Trainer or Admin
@require_POST  # POST only
def proctor_allow(request, incident_id):  # GIVE PERMISSION: student can start again
    incident = get_object_or_404(SecurityIncident, id=incident_id, reviewed=False)  # Pending alert
    incident.reviewed = True  # Mark as handled
    incident.approved_by = request.user  # Who allowed
    incident.approved_at = timezone.now()  # When allowed
    incident.save()  # Write to database
    attempt = incident.attempt  # The locked attempt
    if attempt and attempt.status == ExamAttempt.LOCKED:  # Still locked?
        attempt.status = ExamAttempt.IN_PROGRESS  # UNLOCK the test
        attempt.save(update_fields=['status'])  # Write to database
    return JsonResponse({'ok': True})  # Reply


@role_required('TRAINER', 'ADMIN')  # Trainer or Admin
@require_POST  # POST only
def set_code_marks(request, attempt_id, question_id):  # Trainer gives / changes marks of one program
    attempt = get_object_or_404(ExamAttempt, id=attempt_id, status=ExamAttempt.SUBMITTED)
    question = get_object_or_404(attempt.model_test.questions, id=question_id, qtype='CODE')
    raw = request.POST.get('marks', '').strip()
    if _blank(attempt.answers.get(str(question.id))) or not raw.isdecimal() or int(raw) > question.marks:
        messages.error(request, f'Enter a whole number from 0 to {question.marks} for an answered program.')
    else:
        marks = dict(attempt.code_marks or {})
        entry = dict(marks.get(str(question.id)) or {'checks': []})
        entry.update(awarded=int(raw), by='trainer', note=request.POST.get('note', '').strip()[:300])
        marks[str(question.id)] = entry
        attempt.code_marks = marks
        attempt.score = _grade(attempt)['score']
        attempt.save(update_fields=['code_marks', 'score'])
        messages.success(request, f'Marks saved. New score: {attempt.score}.')
    return redirect('exam_result', attempt_id=attempt.id)


@role_required('STUDENT')  # Waiting page asks: am I allowed now?
@require_GET
def approval_state(request, assignment_id):
    assignment = get_object_or_404(TestAssignment, id=assignment_id, student=request.user, is_active=True)
    return JsonResponse({'approved': assignment.approved})


@role_required('TRAINER', 'ADMIN')  # Admin / trainer: students waiting to start
def start_requests(request):
    waiting = TestAssignment.objects.filter(is_active=True, approved=False, requested_at__isnull=False).select_related('student', 'model_test').order_by('requested_at')
    if request.method == 'POST':
        chosen = request.POST.get('allow', '')
        if chosen == 'all':  # Only the students that were listed on the page
            waiting = waiting.filter(id__in=[i for i in request.POST.getlist('listed') if i.isdecimal()])
        else:
            waiting = waiting.filter(id=chosen if chosen.isdecimal() else 0)
        count = waiting.update(approved=True)
        messages.success(request, f'{count} student(s) allowed to start.')
        return redirect('start_requests')
    return render(request, 'exams/start_requests.html', {'waiting': waiting})
