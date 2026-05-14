from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('login/student/', views.student_login, name='student_login'),
    path('login/professor/', views.professor_login, name='professor_login'),
    path('login/admin/', views.admin_login, name='admin_login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
]