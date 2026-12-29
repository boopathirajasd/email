from django.core.management.base import BaseCommand  # Base class for commands
from accounts.models import User  # User model
from training.models import TrainingVideo  # Video model
from exams.models import ModelTest, TestAssignment, Question  # Exam models

# The 12 demo questions (same questions as the HTML test page): (section, type, text, options, answer, marks, explanation)
DEMO_QUESTIONS = [
    (0, 'MCQ', 'Which keyword is used to define a function in Python?', ['function', 'def', 'fun', 'define'], 1, 1, 'Python uses the def keyword to define a function.'),
    (0, 'MCQ', 'Which data structure stores key-value pairs in Python?', ['List', 'Tuple', 'Dictionary', 'Set'], 2, 1, 'A dictionary stores data as key-value pairs.'),
    (0, 'MCQ', 'Which SQL command is used to retrieve records from a table?', ['GET', 'SELECT', 'OPEN', 'FETCH ALL'], 1, 1, 'SELECT retrieves rows from a database table.'),
    (0, 'MCQ', 'What does HTML stand for?', ['Hyper Text Markup Language', 'High Transfer Machine Language', 'Hyperlink Text Management Logic', 'Home Tool Markup Language'], 0, 1, 'HTML means HyperText Markup Language.'),
    (0, 'MCQ', 'Which HTTP status code usually indicates a successful request?', ['404', '500', '200', '301'], 2, 1, 'HTTP 200 means OK / successful.'),
    (1, 'FILL', 'In Python, the ______ statement is used to repeat a block of code while a condition is true.', [], ['while'], 1, 'The while loop repeats while its condition remains true.'),
    (1, 'FILL', 'The SQL command used to add a new row is ______.', [], ['insert', 'insert into'], 1, 'INSERT INTO adds a new record.'),
    (1, 'FILL', 'In Java, a class is declared using the ______ keyword.', [], ['class'], 1, 'The class keyword declares a Java class.'),
    (1, 'FILL', 'CSS stands for Cascading ______ Sheets.', [], ['style'], 1, 'CSS means Cascading Style Sheets.'),
    (2, 'CODE', 'Write a Python program to check whether a number entered by the user is even or odd.', [], 'n = int(input("Enter a number:"))\nif n % 2 == 0:\n    print("Even")\nelse:\n    print("Odd")', 5, 'Read an integer, use n % 2, print Even when remainder is 0, otherwise Odd.'),
    (2, 'CODE', 'Write a C program to read 5 integers into an array and display all the elements using a loop.', [], '#include <stdio.h>\nint main() {\n    int a[5], i;\n    for (i = 0; i < 5; i++) scanf("%d", &a[i]);\n    for (i = 0; i < 5; i++) printf("%d ", a[i]);\n    return 0;\n}', 5, 'Declare an array of 5 integers, read in a loop, print in a second loop.'),
    (2, 'CODE', 'Write a JavaScript function that accepts two numbers and returns their sum.', [], 'function add(a, b) {\n    return a + b;\n}', 5, 'Define a function with two parameters and return a + b.'),
]  # End DEMO_QUESTIONS


class Command(BaseCommand):  # python manage.py create_demo_data
    help = 'Creates demo admin, trainer, student, videos, model tests and questions'  # Help text

    def handle(self, *args, **options):  # Runs the command
        admin, _ = User.objects.get_or_create(username='admin', defaults={'role': 'ADMIN', 'is_staff': True, 'is_superuser': True, 'email': 'admin@rajanivi.com'})  # Admin user
        admin.role, admin.is_staff, admin.is_superuser, admin.is_active = 'ADMIN', True, True, True; admin.set_password('Admin@12345'); admin.save()  # Set admin password
        trainer, _ = User.objects.get_or_create(username='trainer1', defaults={'role': 'TRAINER', 'email': 'trainer@rajanivi.com', 'phone': '9000000001'})  # Trainer user
        trainer.set_password('Trainer@12345'); trainer.save()  # Set trainer password
        demo_students = [  # (username, full name, register number, department, batch)
            ('student1', 'Ravi Kumar', 'RN2026001', 'Computer Science', '2026 Morning'),  # Demo student 1
            ('student2', 'Anitha Devi', 'RN2026002', 'Information Technology', '2026 Morning'),  # Demo student 2
            ('student3', 'Karthik Raja', 'RN2026003', 'Electronics', '2026 Evening'),  # Demo student 3
        ]  # End demo_students
        students = []  # Created students
        for username, full_name, reg_no, dept, batch in demo_students:  # Loop over demo students
            student, _ = User.objects.get_or_create(username=username, defaults={'role': 'STUDENT'})  # Create student if missing
            student.first_name, student.register_number = full_name, reg_no  # Full name + register number
            student.email, student.phone = f'{username}@rajanivi.com', '90000000' + username[-1].zfill(2)  # Email + phone
            student.college, student.department, student.batch = 'Raja Nivi Arts and Science College', dept, batch  # College details
            student.location, student.qualification = 'Madurai', 'B.E'  # Location + qualification
            student.set_password('Student@12345'); student.save()  # Set student password
            students.append(student)  # Remember the student
        for n in range(1, 6):  # Create 5 sample tests
            video, _ = TrainingVideo.objects.get_or_create(title=f'Training Video {n}', defaults={'description': f'Lesson {n}'})  # Video for the test
            test, _ = ModelTest.objects.get_or_create(test_number=n, defaults={'title': f'Model Test {n}', 'duration_minutes': 30, 'total_marks': 24, 'is_published': n <= 3, 'required_video': video})  # Test (1-3 published)
            if not test.questions.exists():  # Add demo questions only once
                for order, (sec, typ, text, opts, ans, marks, why) in enumerate(DEMO_QUESTIONS, start=1):  # Loop over questions
                    Question.objects.create(model_test=test, order=order, section=sec, qtype=typ, text=text, options=opts, answer=ans, marks=marks, explanation=why)  # Save question (add_language_tests adds its partial-mark rubric)
            for student in students:  # Loop over demo students
                TestAssignment.objects.get_or_create(student=student, model_test=test)  # Assign every demo student
        self.stdout.write(self.style.SUCCESS('Demo data created.'))  # Print result
        self.stdout.write('admin / Admin@12345 | trainer1 / Trainer@12345 | student1, student2, student3 / Student@12345')  # Print logins
