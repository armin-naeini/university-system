from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Term, CourseOffering


def home(request):
    """صفحه اصلی دانشگاه"""
    # اگر کاربر لاگین کرده، هدایت به داشبورد مربوطه
    if request.user.is_authenticated:
        if request.user.user_type == 'student':
            return redirect('student_panel:dashboard')  # ✅
        elif request.user.user_type == 'professor':
            return redirect('professor_panel:dashboard')  # ✅
        elif request.user.user_type == 'admin':
            return redirect('admin_panel:dashboard')  # ✅

    # دریافت ترم فعال برای نمایش
    active_term = Term.objects.filter(is_active=True).first()

    context = {
        'active_term': active_term,
    }
    return render(request, 'core/home.html', context)


@login_required
def profile(request):
    """پروفایل کاربر"""
    context = {
        'user': request.user,
    }
    return render(request, 'core/profile.html', context)