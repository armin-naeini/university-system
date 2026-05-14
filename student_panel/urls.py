from django.urls import path
from . import views

app_name = 'student_panel'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('courses/', views.course_list, name='course_list'),
    path('enroll/<int:class_group_id>/', views.enroll_course, name='enroll'),
    path('drop/<int:enrollment_id>/', views.drop_course, name='drop'),
    path('schedule/', views.weekly_schedule, name='schedule'),
    path('transcript/', views.transcript, name='transcript'),
]