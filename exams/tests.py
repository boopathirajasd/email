import json  # Build JSON requests
from datetime import timedelta  # Move the deadline into the past
from django.core.cache import cache  # Clear the login counter between tests
from io import StringIO  # Hide the demo-data messages
from django.core.management import call_command  # Create the demo data
from django.test import TestCase  # Test base class
from django.urls import reverse  # Build URLs
from django.utils import timezone  # Current time

from accounts.models import User  # User model
from exams.models import ModelTest, Question, ExamAttempt, TestAssignment  # Exam models
from security.models import SecurityIncident  # Red alerts


def post_json(client, url, data=None):  # POST JSON like the browser does
    return client.post(url, json.dumps(data or {}), content_type='application/json')  # Send request


class SecureTestFlow(TestCase):  # Tests for student details, timer, red alerts and the result page
    def setUp(self):  # Runs before every test
        cache.clear()  # Fresh login counters
        call_command('create_demo_data', stdout=StringIO())  # Admin, trainer, 3 students, 5 tests
        ModelTest.objects.update(need_approval=False)  # Start permission is tested separately
        self.test = ModelTest.objects.get(test_number=1)  # Published demo test
        self.s1 = User.objects.get(username='student1')  # Student 1
        self.s2 = User.objects.get(username='student2')  # Student 2
        self.client.login(username='student1', password='Student@12345')  # Log in as student 1

    def start(self):  # Open the test page, accept the declaration and start the timer
        page = self.client.get(reverse('take_test', args=[self.test.id]))  # Open test page
        self.assertEqual(page.status_code, 200)  # Page opened
        self.attempt = ExamAttempt.objects.get(student=self.s1, model_test=self.test)  # The attempt
        r = post_json(self.client, reverse('api_start', args=[self.attempt.id]), {'declaration': True})  # Start
        self.assertTrue(r.json()['ok'])  # Started
        return page  # Return the page

    def answers_all_correct(self):  # Dictionary with the right answer for every auto-graded question
        out = {}  # Result
        for q in self.test.questions.all():  # Loop over questions
            if q.qtype == 'MCQ':  # Multiple choice
                out[str(q.id)] = int(q.answer)  # Right option number
            elif q.qtype == 'FILL':  # Fill in the blank
                out[str(q.id)] = q.answer[0]  # First accepted word
        return out  # Answers

    # ---- candidate details ----
    def test_incomplete_profile_cannot_start(self):  # Missing details block the test
        self.s1.college = ''; self.s1.save()  # Remove one detail
        r = self.client.get(reverse('take_test', args=[self.test.id]))  # Open test
        self.assertRedirects(r, reverse('student_profile'))  # Sent to the details form

    def test_register_number_must_be_unique(self):  # Two students cannot share a register number
        r = self.client.post(reverse('student_profile'), {'first_name': 'Ravi', 'register_number': 'rn2026002', 'email': 'a@b.com', 'phone': '1', 'college': 'C', 'department': 'D', 'batch': 'B', 'location': 'L', 'qualification': 'Q'})  # Use student2's number
        self.assertContains(r, 'belongs to another student')  # Error shown

    def test_registration_saves_details(self):  # Public registration stores the new details
        self.client.logout()  # Not logged in
        r = self.client.post(reverse('register'), {'first_name': 'New Student', 'username': 'newstu', 'register_number': 'xy77', 'email': 'n@s.com', 'phone': '9876543210', 'college': 'ABC', 'department': 'CSE', 'batch': '2026', 'location': 'Madurai', 'qualification': 'BE', 'password1': 'Str0ng!Pass99', 'password2': 'Str0ng!Pass99'})  # Register
        self.assertRedirects(r, reverse('login'))  # Success
        u = User.objects.get(username='newstu')  # The new user
        self.assertEqual((u.role, u.register_number, u.college, u.first_name), ('STUDENT', 'XY77', 'ABC', 'New Student'))  # Details saved, role forced

    # ---- timer + start ----
    def test_declaration_required(self):  # The declaration must be accepted
        self.client.get(reverse('take_test', args=[self.test.id]))  # Create attempt
        attempt = ExamAttempt.objects.get(student=self.s1, model_test=self.test)  # Attempt
        r = post_json(self.client, reverse('api_start', args=[attempt.id]), {})  # No declaration
        self.assertEqual(r.status_code, 400)  # Refused
        self.assertIsNone(ExamAttempt.objects.get(pk=attempt.pk).deadline)  # Timer did not start

    def test_save_and_submit_need_a_started_test(self):  # API calls before the start gate are refused
        self.client.get(reverse('take_test', args=[self.test.id]))  # Create attempt
        attempt = ExamAttempt.objects.get(student=self.s1, model_test=self.test)  # Attempt
        self.assertEqual(post_json(self.client, reverse('api_save', args=[attempt.id]), {'answers': {}}).status_code, 403)  # Save refused
        self.assertEqual(post_json(self.client, reverse('api_submit', args=[attempt.id]), {'answers': {}}).status_code, 403)  # Submit refused

    def test_client_cannot_stop_the_clock(self):  # The server clock decides the time, not the browser
        self.start()  # Start the test
        ExamAttempt.objects.filter(pk=self.attempt.pk).update(deadline=timezone.now() + timedelta(seconds=100))  # 100 seconds left on the server
        r = post_json(self.client, reverse('api_save', args=[self.attempt.id]), {'answers': {}, 'seconds_left': 99999})  # Browser lies
        self.assertLessEqual(r.json()['seconds_left'], 100)  # Server time wins

    def test_late_save_auto_submits(self):  # Time over: the test is submitted with the saved answers
        self.start()  # Start the test
        ExamAttempt.objects.filter(pk=self.attempt.pk).update(deadline=timezone.now() - timedelta(seconds=500))  # Deadline long passed
        r = post_json(self.client, reverse('api_save', args=[self.attempt.id]), {'answers': self.answers_all_correct()})  # Late answers
        self.assertEqual(r.status_code, 403)  # Refused
        a = ExamAttempt.objects.get(pk=self.attempt.pk)  # Reload
        self.assertEqual((a.status, a.auto_submitted, a.score), ('SUBMITTED', True, 0))  # Late answers were ignored

    # ---- red alerts ----
    def test_red_alert_locks_and_pauses_time(self):  # Violation -> lock, record, frozen server time
        self.start()  # Start the test
        ExamAttempt.objects.filter(pk=self.attempt.pk).update(deadline=timezone.now() + timedelta(seconds=600))  # 10 minutes left
        r = post_json(self.client, reverse('api_violation', args=[self.attempt.id]), {'reason': 'Tab switch', 'answers': {}})  # Red alert
        self.assertEqual(r.json()['status'], 'LOCKED')  # Locked
        a = ExamAttempt.objects.get(pk=self.attempt.pk)  # Reload
        self.assertIsNone(a.deadline)  # Timer stopped
        self.assertTrue(595 <= a.seconds_left <= 600)  # Time frozen from the server clock
        self.assertEqual(SecurityIncident.objects.filter(attempt=a).count(), 1)  # Incident recorded
        self.assertEqual(post_json(self.client, reverse('api_save', args=[a.id]), {'answers': {}}).status_code, 403)  # Cannot save while locked
        self.assertEqual(post_json(self.client, reverse('api_start', args=[a.id]), {}).status_code, 403)  # Cannot restart without permission

    def test_trainer_permission_then_resume(self):  # Trainer allows, student resumes
        self.start()  # Start the test
        post_json(self.client, reverse('api_violation', args=[self.attempt.id]), {'reason': 'x'})  # Red alert
        incident = SecurityIncident.objects.get(attempt=self.attempt)  # The incident
        self.client.logout(); self.client.login(username='trainer1', password='Trainer@12345')  # Trainer
        self.assertEqual(self.client.post(reverse('proctor_allow', args=[incident.id])).status_code, 200)  # Allow
        self.client.logout(); self.client.login(username='student1', password='Student@12345')  # Student again
        r = post_json(self.client, reverse('api_start', args=[self.attempt.id]), {'declaration': True})  # Resume
        self.assertTrue(r.json()['ok'])  # Timer running again
        self.assertIsNotNone(ExamAttempt.objects.get(pk=self.attempt.pk).deadline)  # Deadline set

    def test_reload_while_running_locks_test(self):  # Opening the page again (second tab / crash) is a red alert
        self.start()  # Start the test
        self.client.get(reverse('take_test', args=[self.test.id]))  # Second page load
        a = ExamAttempt.objects.get(pk=self.attempt.pk)  # Reload
        self.assertEqual(a.status, 'LOCKED')  # Locked by the server
        self.assertEqual(a.incidents.count(), 1)  # Recorded

    def test_too_many_red_alerts_auto_submit(self):  # max_red_alerts reached -> submitted automatically
        self.test.max_red_alerts = 2; self.test.save()  # Limit of two
        self.start()  # Start
        post_json(self.client, reverse('api_violation', args=[self.attempt.id]), {'reason': 'one'})  # Alert 1 (locked)
        ExamAttempt.objects.filter(pk=self.attempt.pk).update(status='IN_PROGRESS')  # Pretend the trainer allowed
        r = post_json(self.client, reverse('api_violation', args=[self.attempt.id]), {'reason': 'two'})  # Alert 2
        self.assertEqual(r.json()['status'], 'SUBMITTED')  # Auto-submitted
        a = ExamAttempt.objects.get(pk=self.attempt.pk)  # Reload
        self.assertTrue(a.auto_submitted)  # Flag set
        self.assertIn('2 red alerts', a.submit_note)  # Reason saved

    # ---- result page ----
    def test_result_shows_missed_answers(self):  # The main request: missed questions + correct answers after the test
        self.start()  # Start
        qs = list(self.test.questions.all())  # Questions
        first_mcq = next(q for q in qs if q.qtype == 'MCQ')  # One MCQ
        second_mcq = [q for q in qs if q.qtype == 'MCQ'][1]  # Another MCQ
        first_fill = next(q for q in qs if q.qtype == 'FILL')  # One fill question
        wrong = (int(first_mcq.answer) + 1) % len(first_mcq.options)  # A wrong option number
        answers = {str(first_mcq.id): wrong, str(second_mcq.id): int(second_mcq.answer), str(first_fill.id): 'wrong word'}  # Mixed answers
        r = post_json(self.client, reverse('api_submit', args=[self.attempt.id]), {'answers': answers})  # Submit
        self.assertTrue(r.json()['ok'])  # Submitted
        page = self.client.get(r.json()['result_url'])  # Result page
        self.assertEqual(page.status_code, 200)  # Opened
        self.assertContains(page, first_mcq.options[int(first_mcq.answer)])  # Correct option of the wrong MCQ is shown
        self.assertContains(page, first_mcq.explanation)  # Explanation is shown
        self.assertContains(page, first_fill.answer[0])  # Correct fill word is shown
        self.assertContains(page, 'Not answered')  # Unanswered questions are listed
        self.assertEqual(ExamAttempt.objects.get(pk=self.attempt.pk).score, second_mcq.marks)  # Only the one correct answer scored
        sample = next(q for q in qs if q.qtype == 'CODE').answer.split('\n')[0]  # First line of a sample program
        self.assertContains(page, sample.replace('"', '&quot;'))  # Sample solution of an unanswered program is shown

    def test_result_hidden_from_other_students_but_not_trainer(self):  # Result access rules
        self.start()  # Start
        r = post_json(self.client, reverse('api_submit', args=[self.attempt.id]), {'answers': {}})  # Submit empty
        url = r.json()['result_url']  # Result URL
        self.client.logout(); self.client.login(username='student2', password='Student@12345')  # Other student
        self.assertEqual(self.client.get(url).status_code, 403)  # Blocked
        self.client.logout(); self.client.login(username='trainer1', password='Trainer@12345')  # Trainer
        self.assertEqual(self.client.get(url).status_code, 200)  # Allowed

    def test_show_answers_off_hides_correct_answers_from_student(self):  # Trainer option: do not reveal answers
        self.test.show_answers = False; self.test.save()  # Turn option off
        self.start()  # Start
        r = post_json(self.client, reverse('api_submit', args=[self.attempt.id]), {'answers': {}})  # Submit empty
        page = self.client.get(r.json()['result_url'])  # Result page
        self.assertContains(page, 'Answers are hidden')  # Notice shown
        first = self.test.questions.filter(qtype='MCQ').first()  # An MCQ
        self.assertNotContains(page, first.explanation)  # Explanation not in HTML
        self.assertNotContains(page, 'Correct answer:')  # No correct-answer rows

    def test_result_not_available_before_submit(self):  # No peeking while the test is running
        self.start()  # Start
        r = self.client.get(reverse('exam_result', args=[self.attempt.id]))  # Try the result
        self.assertRedirects(r, reverse('student_dashboard'))  # Refused

    def test_cannot_retake_after_submit(self):  # One attempt only
        self.start()  # Start
        post_json(self.client, reverse('api_submit', args=[self.attempt.id]), {'answers': {}})  # Submit
        r = self.client.get(reverse('take_test', args=[self.test.id]))  # Open the test again
        self.assertRedirects(r, reverse('exam_result', args=[self.attempt.id]))  # Sent to the result
        self.assertEqual(post_json(self.client, reverse('api_start', args=[self.attempt.id]), {'declaration': True}).status_code, 403)  # Cannot restart

    # ---- no answer leaks + shuffle ----
    def test_test_page_never_contains_answers(self):  # Answers are only graded on the server
        page = self.client.get(reverse('take_test', args=[self.test.id])).content.decode()  # Test page HTML
        for q in self.test.questions.all():  # Loop over questions
            self.assertNotIn(q.explanation, page)  # No explanation in the page
            if q.qtype == 'CODE':  # Programming
                self.assertNotIn(q.answer.split('\n')[0], page)  # No sample solution in the page

    def test_shuffle_keeps_grading_correct(self):  # Shuffled options still grade by the original option number
        self.start()  # Start
        post_json(self.client, reverse('api_submit', args=[self.attempt.id]), {'answers': self.answers_all_correct()})  # All correct
        a = ExamAttempt.objects.get(pk=self.attempt.pk)  # Reload
        self.assertEqual(a.score, 9)  # 5 MCQ + 4 FILL, programming pending

    def test_shuffle_differs_between_students(self):  # Different students get different orders (when shuffle is on)
        def ids(username, password):  # Question ids in the order shown to a student
            self.client.logout(); self.client.login(username=username, password=password)  # Log in
            return [q['id'] for q in self.client.get(reverse('take_test', args=[self.test.id])).context['questions']]  # Order
        a = ids('student1', 'Student@12345')  # Student 1 order
        orders = {tuple(ids(u, 'Student@12345')) for u in ('student2', 'student3')} | {tuple(a)}  # All orders
        self.assertGreater(len(orders), 1)  # Not everybody has the same order
        self.test.shuffle_questions = False; self.test.save()  # Turn shuffle off
        plain = [q.id for q in self.test.questions.all()]  # Trainer order
        self.assertEqual(ids('student2', 'Student@12345'), plain)  # Trainer order is used

    # ---- staff pages ----
    def test_students_cannot_open_staff_pages(self):  # Role protection
        for name in ('attendees', 'attendees_export', 'results_list', 'results_export', 'proctor_panel'):  # Staff URLs
            self.assertEqual(self.client.get(reverse(name)).status_code, 403, name)  # Blocked

    def test_trainer_assigns_and_removes_attendees(self):  # Roster management
        test4 = ModelTest.objects.get(test_number=4)  # Demo test 4
        TestAssignment.objects.filter(model_test=test4).delete()  # Start with nobody assigned
        self.client.logout(); self.client.login(username='trainer1', password='Trainer@12345')  # Trainer
        self.client.post(reverse('attendees'), {'test': test4.id, 'action': 'assign', 'students': [self.s1.id, self.s2.id]})  # Assign two
        self.assertEqual(TestAssignment.objects.filter(model_test=test4, is_active=True).count(), 2)  # Both assigned
        page = self.client.get(reverse('attendees') + f'?test={test4.id}&only=assigned')  # Roster for the test
        self.assertContains(page, 'RN2026001'); self.assertNotContains(page, 'RN2026003')  # Only attendees listed
        self.client.post(reverse('attendees'), {'test': test4.id, 'action': 'unassign', 'students': [self.s2.id]})  # Remove one
        self.assertEqual(TestAssignment.objects.filter(model_test=test4, is_active=True).count(), 1)  # One left

    def test_started_student_is_not_removed(self):  # Records of started tests are kept
        self.start()  # Student 1 starts test 1
        self.client.logout(); self.client.login(username='trainer1', password='Trainer@12345')  # Trainer
        self.client.post(reverse('attendees'), {'test': self.test.id, 'action': 'unassign', 'students': [self.s1.id]})  # Try to remove
        self.assertTrue(TestAssignment.objects.get(student=self.s1, model_test=self.test).is_active)  # Still assigned

    def test_csv_export_is_formula_safe(self):  # Spreadsheet formula injection is neutralised
        self.s2.first_name = '=HYPERLINK("http://evil")'; self.s2.save()  # Malicious name
        self.client.logout(); self.client.login(username='trainer1', password='Trainer@12345')  # Trainer
        body = self.client.get(reverse('attendees_export')).content.decode()  # CSV text
        self.assertIn("'=HYPERLINK", body)  # Prefixed with a quote
        self.assertNotIn(',=HYPERLINK', body)  # Never starts a cell

    def test_results_list_and_export(self):  # Trainer sees the finished test
        self.start()  # Start
        post_json(self.client, reverse('api_submit', args=[self.attempt.id]), {'answers': self.answers_all_correct()})  # Submit
        self.client.logout(); self.client.login(username='trainer1', password='Trainer@12345')  # Trainer
        self.assertContains(self.client.get(reverse('results_list')), 'Ravi Kumar')  # In the list
        self.assertIn('RN2026001', self.client.get(reverse('results_export')).content.decode())  # In the CSV

    # ---- login protection ----
    def test_login_lockout_after_five_failures(self):  # Brute-force protection
        self.client.logout()  # Not logged in
        for _ in range(5):  # Five wrong passwords
            self.client.post(reverse('login'), {'username': 'student1', 'password': 'bad'})  # Wrong
        r = self.client.post(reverse('login'), {'username': 'student1', 'password': 'Student@12345'}, follow=True)  # Right password, but blocked
        self.assertContains(r, 'Too many failed attempts')  # Blocked message
        self.assertFalse(r.context['user'].is_authenticated)  # Not logged in

    # ---- website pages ----
    def test_home_page_is_public(self):  # The root address shows the home page
        self.client.logout()  # Not logged in
        r = self.client.get('/')  # Open /
        self.assertEqual(r.status_code, 200)  # Works (no more 404)
        self.assertContains(r, 'Student Registration')  # Home page content

    def test_forbidden_page_is_friendly(self):  # A student opening a trainer page sees a helpful 403 page
        r = self.client.get(reverse('attendees'))  # Student opens a staff page
        self.assertContains(r, 'not for your account', status_code=403)  # Friendly text
        self.assertContains(r, 'Go to my dashboard', status_code=403)  # Way out
