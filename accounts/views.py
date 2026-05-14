from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import User
from core.models import Student


def login_view(request):
    """صفحه ورود عمومی"""
    return redirect('home')


def student_login(request):
    """ورود دانشجو"""
    if request.method == 'POST':
        national_id = request.POST.get('national_id')
        password = request.POST.get('password')

        try:
            user = User.objects.get(national_id=national_id, user_type='student')
            authenticated_user = authenticate(request, username=user.username, password=password)

            if authenticated_user is not None:
                login(request, authenticated_user)
                messages.success(request, f'خوش آمدید {user.get_full_name()}')
                return redirect('student_dashboard')
            else:
                messages.error(request, 'رمز عبور اشتباه است.')
        except User.DoesNotExist:
            messages.error(request, 'دانشجویی با این کد ملی یافت نشد.')

    return render(request, 'accounts/student_login.html')


def professor_login(request):
    """ورود استاد"""
    if request.method == 'POST':
        national_id = request.POST.get('national_id')
        password = request.POST.get('password')

        try:
            user = User.objects.get(national_id=national_id, user_type='professor')
            authenticated_user = authenticate(request, username=user.username, password=password)

            if authenticated_user is not None:
                login(request, authenticated_user)
                messages.success(request, f'خوش آمدید دکتر {user.get_full_name()}')
                return redirect('professor_dashboard')
            else:
                messages.error(request, 'رمز عبور اشتباه است.')
        except User.DoesNotExist:
            messages.error(request, 'استادی با این کد ملی یافت نشد.')

    return render(request, 'accounts/professor_login.html')


def admin_login(request):
    """ورود مدیر"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        authenticated_user = authenticate(request, username=username, password=password)

        if authenticated_user is not None and authenticated_user.user_type == 'admin':
            login(request, authenticated_user)
            messages.success(request, f'خوش آمدید {authenticated_user.get_full_name()}')
            return redirect('admin_panel:dashboard')
        else:
            messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')

    return render(request, 'accounts/admin_login.html')