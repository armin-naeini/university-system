from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    # داشبورد
    path('', views.dashboard, name='dashboard'),

    # مدیریت کاربران
    path('users/', views.manage_users, name='manage_users'),
    path('users/add-student/', views.add_student, name='add_student'),
    path('users/add-professor/', views.add_professor, name='add_professor'),
    path('users/<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('users/<int:user_id>/reset-password/', views.reset_password, name='reset_password'),

    # مدیریت دروس
    path('courses/', views.manage_courses, name='manage_courses'),
    path('courses/add/', views.add_course, name='add_course'),
    path('courses/<str:course_code>/edit/', views.edit_course, name='edit_course'),

    # مدیریت ترم‌ها
    path('terms/', views.manage_terms, name='manage_terms'),
    path('terms/add/', views.add_term, name='add_term'),
    path('terms/<int:term_id>/activate/', views.activate_term, name='activate_term'),

    # مدیریت ارائه‌ها
    path('offerings/', views.manage_offerings, name='manage_offerings'),
    path('offerings/add/', views.add_offering, name='add_offering'),
    path('offerings/<int:offering_id>/classes/', views.manage_class_groups, name='manage_class_groups'),

    # گزارش‌ها
    path('reports/', views.reports, name='reports'),
    path('reports/enrollment/', views.enrollment_report, name='enrollment_report'),
    path('reports/students/', views.student_report, name='student_report'),
    path('reports/professors/', views.professor_report, name='professor_report'),

    # پروفایل
    path('profile/', views.admin_profile, name='profile'),
]