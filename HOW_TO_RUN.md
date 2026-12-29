# How to run and use the Raja Nivi Test System

## A. First-time setup (Windows, VS Code terminal)
```
cd RajaNivi_100_Model_Test
python -m venv venv
venv\Scripts\activate
pip install "Django>=5.2,<5.3"
python manage.py migrate
python manage.py create_demo_data
python manage.py runserver
```
Open **http://127.0.0.1:8000/** in **Google Chrome** (the camera and full screen work best there).

## B. Next time (project already set up)
```
venv\Scripts\activate
python manage.py runserver
```
After you copy a NEW version of the project over an old one, always run `python manage.py migrate` once,
and `python manage.py create_demo_data` to refresh the demo students' details.

## C. Logins
| Role | Username | Password |
|---|---|---|
| Admin | admin | Admin@12345 |
| Trainer | trainer1 | Trainer@12345 |
| Students | student1, student2, student3 | Student@12345 |

## D. Page URLs (add http://127.0.0.1:8000 in front)
| Page | URL | Role |
|---|---|---|
| Home page | / | everyone |
| Login | /accounts/login/ | everyone |
| Student registration | /accounts/register/ | new student |
| Student dashboard | /accounts/student-dashboard/ | student |
| My details | /accounts/my-details/ | student |
| Take test | /exams/take/1/ | student |
| Result + missed answers | /exams/result/1/ | student / trainer |
| Trainer dashboard | /accounts/trainer-dashboard/ | trainer |
| Admin dashboard | /accounts/admin-dashboard/ | admin |
| Students + attendees | /exams/attendees/ | trainer / admin |
| All results | /exams/results/ | trainer / admin |
| Live proctoring | /exams/proctor/ | trainer / admin |
| Django admin | /admin/ | admin |

A "403 - not for your account" page means you are logged in with the wrong role (for example a student opening a
trainer page). Click **Logout and switch account**.

## E. The whole concept, step by step
1. **Admin** (`admin`) opens `/admin/` -> **Model tests**: add or edit tests and their questions, set the options
   (Shuffle questions, Max red alerts, Show answers) and tick **Is published**.
2. **Student** registers at `/accounts/register/` (name, register number, college, department, batch, phone...).
3. **Trainer** (`trainer1`) opens **Students**, picks a test, ticks the students who will attend and clicks
   **Add ticked students to this test**.
4. **Student** logs in -> **Take Test** -> ticks the declaration -> **Allow camera and start test**.
   The test runs in full screen with the camera ON; the timer runs on the server.
5. If the student changes tab, exits full screen, turns the camera off or reloads, a **RED ALERT** locks the test.
   The **trainer** opens **Proctoring** and clicks **Allow student to continue**; the student clicks **Resume**.
   (After the "Max red alerts" limit the test is submitted automatically.)
6. Student clicks **Submit test** (or time ends). The **result page** opens: score, and every missed question with
   the correct answer and explanation. It stays available under **My Tests -> View result and answers**.
7. **Trainer** opens **Results** to see all scores and download a CSV, and **Students** to download the student list.

Tip: to test student and trainer together, use two different browsers (or one normal + one private window).

## F. Problems
| Message | Fix |
|---|---|
| "You have unapplied migrations" | `python manage.py migrate` |
| Camera does not start | Use Chrome, open the site as `127.0.0.1` or `localhost`, click Allow for the camera |
| Student cannot start the test | Fill **My Details** completely; the test must be published and assigned by the trainer |
| Forgot to stop the server | Press `Ctrl + C` in the terminal, then run it again |
| Port 8000 busy | `python manage.py runserver 8080` and use port 8080 |
| Run the automatic tests | `python manage.py test` |
