from django.contrib.auth import views as auth_views
from django.urls import path

from .forms import StyledAuthenticationForm
from . import views

urlpatterns = [
    path('', views.home, name='home'),
   path('login/', auth_views.LoginView.as_view(template_name='registration/login.html', authentication_form=StyledAuthenticationForm), name='login'),
path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'), 
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),

    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/register-course/', views.register_course, name='register_course'),
    path('student/grades/', views.student_grades, name='student_grades'),
    path('student/timetable/', views.student_timetable, name='student_timetable'),
    path('student/materials/', views.student_materials, name='student_materials'),

    path('lecturer/dashboard/', views.lecturer_dashboard, name='lecturer_dashboard'),
    path('lecturer/materials/upload/', views.upload_material, name='upload_material'),
    path('lecturer/announcements/create/', views.create_announcement, name='create_announcement'),
    path('lecturer/grades/', views.manage_grades, name='manage_grades'),
    path('lecturer/grades/<int:enrollment_id>/', views.update_grade, name='update_grade'),

    path('admin-panel/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/users/', views.admin_users, name='admin_users'),
    path('admin-panel/courses/', views.admin_courses, name='admin_courses'),
]
