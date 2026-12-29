from django.urls import path  # URL helper
from . import views, staff_views  # Our views

urlpatterns = [  # URL routes of the exams app
    path('take/<int:test_id>/', views.take_test, name='take_test'),  # Student exam page
    path('api/attempt/<int:attempt_id>/state/', views.api_state, name='api_state'),  # Student polls lock state
    path('api/attempt/<int:attempt_id>/start/', views.api_start, name='api_start'),  # Start / resume the server timer
    path('api/attempt/<int:attempt_id>/save/', views.api_save, name='api_save'),  # Autosave answers
    path('api/attempt/<int:attempt_id>/violation/', views.api_violation, name='api_violation'),  # Red alert -> lock
    path('api/attempt/<int:attempt_id>/submit/', views.api_submit, name='api_submit'),  # Submit and grade
    path('result/<int:attempt_id>/', views.result_view, name='exam_result'),  # Result + answers of missed questions
    path('result/<int:attempt_id>/mark/<int:question_id>/', views.set_code_marks, name='set_code_marks'),  # Trainer marks a program
    path('approval/<int:assignment_id>/', views.approval_state, name='approval_state'),  # Student polls permission
    path('requests/', views.start_requests, name='start_requests'),  # Admin allows the start
    path('assign/', staff_views.assign_center, name='assign_center'),  # Assign many tests to many students
    path('students/add/', staff_views.add_student, name='add_student'),  # Trainer creates a student
    path('attendees/', staff_views.attendees, name='attendees'),  # Student details + assign tests
    path('attendees/export/', staff_views.attendees_export, name='attendees_export'),  # Students CSV
    path('results/', staff_views.results_list, name='results_list'),  # All results (trainer / admin)
    path('results/export/', staff_views.results_export, name='results_export'),  # Results CSV
    path('proctor/', views.proctor_panel, name='proctor_panel'),  # Trainer/Admin live panel
    path('proctor/live/', views.proctor_live, name='proctor_live'),  # Live data (JSON)
    path('proctor/allow/<int:incident_id>/', views.proctor_allow, name='proctor_allow'),  # Give permission
]  # End urlpatterns
