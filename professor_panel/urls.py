from django.urls import path
from . import views

app_name = 'professor_panel'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('class/<int:offering_id>/', views.class_roster, name='class_roster'),
    path('class/<int:offering_id>/grades/', views.submit_grades, name='submit_grades'),
    path('class/<int:offering_id>/attendance/', views.attendance, name='attendance'),
    path('class/<int:offering_id>/attendance-report/', views.attendance_report, name='attendance_report'),
    path('class/<int:offering_id>/grade-report/', views.grade_report, name='grade_report'),
]