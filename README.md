# Raja Nivi Center - 100 Model Test System (Part 1 + Part 2 + Secure Test)

Complete Django project. Every Python line has a comment.

Includes: custom User (Admin/Trainer/Student), student registration, login/logout, role dashboards,
**secure student test with camera ON, red-alert lock and trainer/admin permission**.

## Quick run (Windows CMD / VS Code terminal)
```
cd RajaNivi_100_Model_Test
python -m venv venv
venv\Scripts\activate
pip install "Django>=5.2,<5.3"
python manage.py migrate
python manage.py create_demo_data
python manage.py runserver
```
Open http://127.0.0.1:8000/  (home page) - full guide with all URLs: see HOW_TO_RUN.md

| Role | Username | Password |
|---|---|---|
| Admin | admin | Admin@12345 |
| Trainer | trainer1 | Trainer@12345 |
| Student | student1 / student2 / student3 | Student@12345 |

## How the secure test works
1. Student: dashboard -> **Take Test** -> click **Allow camera & start test** (camera + full screen start).
2. Student writes the test (MCQ, fill in the blanks, programming). Answers autosave on the server.
3. If the student changes tab, minimizes, exits full screen, turns the camera off, or reloads the page:
   **RED ALERT** - the test is **locked on the server**, the timer is paused, a full-screen red lock appears.
4. Trainer / Admin: dashboard -> **Open Live Proctoring Panel** (/exams/proctor/). The red row shows the reason.
   Click **Allow student to continue**.
5. Student screen turns green: **Permission granted - Resume test** -> camera + full screen restart -> test continues.

Use two different browsers (or one normal + one private window) to try student and trainer at the same time.
Camera works on http://127.0.0.1 / localhost (browsers require localhost or https for the camera).

## Add / edit questions
Django admin -> Model tests -> open a test -> questions are listed inside it.

## Use MySQL instead of SQLite
```
pip install mysqlclient
set DB_ENGINE=mysql
set DB_NAME=rajanivi_db
set DB_USER=root
set DB_PASSWORD=your_password
python manage.py migrate
```
(Create the database first: CREATE DATABASE rajanivi_db CHARACTER SET utf8mb4;)

## Notes
- The camera is shown live to the student and must stay ON; video is NOT recorded or uploaded.
- Browsers cannot be 100% locked down: this stops normal cheating and records every red alert, but use a
  real invigilator for high-stakes exams. The approval PIN from the old HTML file is gone: permission is now
  given only by a logged-in trainer/admin on the server.
- See RUN_OUTPUT.md for real run output and output_screenshots/ for pages.


## NEW in this version
**1. Student details (who attends the test)**
- Registration and *My Details* page now collect: full name, register number (unique), college, department, batch, phone, email.
- A student cannot start a test until all details are filled. Details are shown on the test screen and the result page.
- Trainer/Admin -> **Students** (`/exams/attendees/`): see every student's details, search/filter by batch, pick a test, tick students and
  **Add / Remove attendees**. Shows status per student (not started / in progress / RED ALERT / submitted) and score. **Download CSV** included.

**2. Answers of missed questions after the test**
- After submit (or auto-submit) the student sees `/exams/result/<id>/`: score, correct / wrong / not answered, red alerts, time used, and a
  **"Questions you missed"** list with *your answer, the correct answer and the explanation*. Programming questions show the sample solution.
- Students can open the result again any time from the dashboard (**View result and answers**). Trainer/Admin: **Results** page, all students, CSV.
- Answers are never sent to the browser during the test; they are graded on the server.

**3. Test options (Django admin -> Model tests)**
| Option | Meaning |
|---|---|
| Shuffle questions | Each student gets a different question and MCQ option order (default ON) |
| Max red alerts | Test is auto-submitted after this many red alerts (default 5, 0 = never) |
| Show answers | Show correct answers of missed questions to the student after submit (default ON) |

**4. Extra security**
- Timer runs on the **server clock**; the browser cannot pause or extend time. Late answers after time-over are ignored and the test is auto-submitted.
- Student must tick a declaration before starting. Opening the test in a second tab, crash or reload = red alert.
- One attempt only; students cannot read other students' results; staff pages are role-protected.
- Login lock for 15 minutes after 5 wrong passwords; secure cookies, HTTPS redirect and HSTS when `DEBUG=0`
  (then you must set the `SECRET_KEY` environment variable). CSV exports are protected from spreadsheet formula injection.
- Print / save / view-source / dev-tools shortcuts are blocked during the test; question text cannot be selected.

Run the 25 automated tests: `python manage.py test`

**Upgrading an existing database:** `python manage.py migrate` (new columns), then open each old student's *My Details* page
(or edit them in Django admin) because the new details are required to take a test.

## NEW: language tests, assign page, partial marks

**Run once after copying this version**
```
python manage.py migrate
python manage.py add_language_tests
```
`add_language_tests` adds Python, Java, C, C++, C#, JavaScript, SQL, HTML/CSS and PHP tests (10 questions, 18 marks each).
It does not change users or passwords. `--assign-all` also gives them to all existing students.

**New student**
- Trainer/Admin -> **Add new student** (`/exams/students/add/`): create the login and tick tests.
- **Assign tests** (`/exams/assign/`): many tests to many students. Tick "Auto assign to new students" so self-registered students get tests automatically.

**Partial marks (example 3/5)**
- MCQ and fill-in-the-blank are right or wrong. Programming answers are checked point by point (the "rubric").
- The code is NOT executed. The check looks for the important parts, so a program with mistakes can still get marks.
  The trainer should review: Results -> View answers -> change marks -> **Save marks**.
- Add your own questions in Django admin. Leave the rubric empty to mark by hand.
- Tests submitted before this update are not re-marked automatically; the trainer can enter their program marks.

## NEW: 100 mark assessment test
```
python manage.py migrate
python manage.py add_100_mark_test
```
50 questions x 2 marks = 100: Multiple Choice, Multiple Answer, Single Line, True or False, Scenario (10 each, 10 per page, 60 minutes).
Add `--assign-all` to give it to every existing student, or use Assign tests.
- Multiple answer: each right tick earns 1 mark, each wrong tick removes 1 (never below 0).
- Single line: compared with the accepted answers (capitals and extra spaces ignored). A different correct wording is marked wrong, so add it to the accepted answers in Django admin.
