# RUN OUTPUT - Secure Test with Camera ON + Red Alert Lock + Trainer/Admin Permission

All output below is REAL (Django 5.2.20, SQLite, Chromium with a fake camera, two browsers at the same time:
one student, one trainer).

## 1. Setup commands
```
$ python manage.py makemigrations
Migrations for 'exams':
  exams/migrations/0002_examattempt_answers_examattempt_seconds_left_and_more.py
    + Add field answers to examattempt
    + Add field seconds_left to examattempt
    + Add field status to examattempt
    + Add field submitted_at to examattempt
    + Create model Question
Migrations for 'security':
  security/migrations/0002_securityincident_approved_at_and_more.py
    + Add field approved_at to securityincident
    + Add field approved_by to securityincident
    + Add field attempt to securityincident

$ python manage.py check
System check identified no issues (0 silenced).

$ python manage.py migrate
  Applying admin.0002_logentry_remove_auto_add... OK
  Applying admin.0003_logentry_add_action_flag_choices... OK
  Applying training.0001_initial... OK
  Applying exams.0001_initial... OK
  Applying exams.0002_examattempt_answers_examattempt_seconds_left_and_more... OK
  Applying security.0001_initial... OK
  Applying security.0002_securityincident_approved_at_and_more... OK
  Applying sessions.0001_initial... OK

$ python manage.py create_demo_data
Demo data created.
admin / Admin@12345 | trainer1 / Trainer@12345 | student1 / Student@12345
```

## 2. Live test - student + trainer at the same time
```
1. Student opens exam page: http://127.0.0.1:8000/exams/take/1/
   Start gate visible: True
2. After "Allow camera & start": gate hidden=True, camera box visible=True, fullscreen=True
   Camera track live: live
3. Student answered Q1 and Q2 (autosaved)
4. RED ALERT triggered (window focus lost): lock screen visible=True
   Lock text: The test window lost focus. Do not open other windows or applications. Your answers are saved. The timer is paused.
   Test area covered by lock screen (clicks blocked): True
   Student tries to submit while locked -> server replies: 403 Test is locked. Wait for the invigilator.
   Student tries to save/change answers while locked -> HTTP 403
5. Trainer panel shows RED ALERT row: student1 | Model Test 1 | RED ALERT - LOCKED | 29:58 | The test window lost focus. Do not open other windows or applications. | 11:45:59 | Allow student to continue
   Student still locked after 3s with no permission: True, resume button visible=False
6. Trainer clicked "Allow student to continue"
7. Student screen: PERMISSION GRANTED
8. Student clicked Resume: lock hidden=True, fullscreen=True
   Previous answers kept: Q1 radio checked after navigating back
   Q1 answered state: True
9. Submitted. Result: score 9/24 | correct 9 | wrong 0 | unanswered 2 | Auto-scored percentage: 38% · Red alerts: 1 · Submitted: 12/19/2026, 5:16:07 PM
10. Re-open submitted test -> redirected to: http://127.0.0.1:8000/accounts/student-dashboard/
11. Reloading the page during a test -> lock screen visible=True | The test page was reloaded, closed or left. Your answers are saved. The timer is paused.

DATABASE after test:
  attempt id=1 student=student1 status=SUBMITTED score=9
  attempt id=2 student=student1 status=LOCKED score=0
  incident id=1 attempt=1 reason="The test window lost focus. Do not open other windows or applications." allowed=1 approved_by=trainer1
  incident id=2 attempt=2 reason="The test page was reloaded, closed or left." allowed=0 approved_by=None

--- extra checks ---
A. Reopening the test that was locked by reload -> still locked: RED ALERT - TEST LOCKED
B. Trainer allowed, student resumed. Camera live: live
C. Camera turned OFF -> RED ALERT: Camera was turned off or disconnected. Your answers are saved. The timer is paused.
D. Exit full screen -> RED ALERT: You exited full-screen mode. Your answers are saved. The timer is paused.
```

## 3. Screenshots (output_screenshots/)
| File | Shows |
|---|---|
| 01_student_dashboard_take_test.png | Student dashboard with "Take Test" button |
| 02_start_gate.png | Start screen: camera + full screen must be allowed |
| 03_test_running_camera_on.png | Test running, camera preview + CAMERA ON |
| 04_red_alert_locked.png | RED ALERT - test locked, timer paused |
| 05_trainer_sees_red_alert.png | Trainer panel: red row + "Allow student to continue" |
| 06_permission_granted.png | Student screen after the trainer allowed |
| 07_test_resumed.png | Test continues, answers kept |
| 08_submit_confirm.png | Submit confirmation |
| 09_result.png | Result statement with answer review |
| 10_reload_locks_test.png | Reloading the page locks the test |
| 11_camera_off_red_alert.png | Camera turned off = red alert |

## 4. What triggers a RED ALERT (test locked on the SERVER)
- Switch tab / minimize / window loses focus
- Exit full screen
- Camera turned off or disconnected
- Reload / close / leave the test page

## 5. Checklist - all passed
- [x] Test cannot start without camera permission and full screen
- [x] Red alert locks the test; lock screen covers the whole page; timer paused
- [x] Locked student cannot submit (HTTP 403) or change answers (HTTP 403)
- [x] Trainer/Admin sees the red alert live and clicks Allow
- [x] Student resumes ONLY after Allow; previous answers are kept
- [x] Reloading while locked keeps the test locked
- [x] Server grades answers; correct answers are not sent to the browser before submit
- [x] Submitted test cannot be opened again
