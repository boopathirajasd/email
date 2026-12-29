from django.urls import path  # URL helper
from . import views  # Our views

urlpatterns = [  # URL routes of the accounts app
    path('', views.home, name='home'),  # /accounts/
    path('register/', views.register_student, name='register'),  # Student registration
    path('login/', views.login_view, name='login'),  # Login
    path('logout/', views.logout_view, name='logout'),  # Logout
    path('dashboard/', views.dashboard, name='dashboard'),  # Role redirect
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),  # Admin dashboard
    path('trainer-dashboard/', views.trainer_dashboard, name='trainer_dashboard'),  # Trainer dashboard
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),  # Student dashboard
    path('my-details/', views.student_profile, name='student_profile'),  # Candidate details form
]  # End urlpatterns
