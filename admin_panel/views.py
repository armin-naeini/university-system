from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from accounts.models import User
from core.models import (
    Department, Major, Student, Professor, Course,
    Term, CourseOffering, ClassGroup, Enrollment
)
from core.services import AdminService


def is_admin(user):
    """بررسی اینکه کاربر مدیر است"""
    return user.is_authenticated and user.user_type == 'admin'


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def dashboard(request):
    import jdatetime

    stats = AdminService.get_system_statistics()

    # تبدیل تاریخ‌های ترم فعال
    if stats.get('active_term'):
        term = stats['active_term']
        term.reg_start_fa = jdatetime.datetime.fromgregorian(datetime=term.registration_start).strftime('%Y/%m/%d')
        term.reg_end_fa = jdatetime.datetime.fromgregorian(datetime=term.registration_end).strftime('%Y/%m/%d')
        term.term_start_fa = jdatetime.date.fromgregorian(date=term.term_start).strftime('%Y/%m/%d')
        term.term_end_fa = jdatetime.date.fromgregorian(date=term.term_end).strftime('%Y/%m/%d')

    context = {
        'stats': stats,
    }

    return render(request, 'admin_panel/dashboard.html', context)


# ==================== مدیریت کاربران ====================

@login_required
@user_passes_test(is_admin, login_url='admin_login')
def manage_users(request):
    import jdatetime

    users = User.objects.all().select_related('student_profile', 'professor_profile')

    user_type = request.GET.get('user_type', '')
    if user_type:
        users = users.filter(user_type=user_type)

    search = request.GET.get('search', '')
    if search:
        users = users.filter(
            models.Q(first_name__icontains=search) |
            models.Q(last_name__icontains=search) |
            models.Q(national_id__icontains=search) |
            models.Q(username__icontains=search)
        )

    # تبدیل تاریخ آخرین ورود
    users_list = []
    for u in users:
        if u.last_login:
            u.last_login_fa = jdatetime.datetime.fromgregorian(datetime=u.last_login).strftime('%Y/%m/%d %H:%M')
        else:
            u.last_login_fa = '-'
        users_list.append(u)

    context = {
        'users': users_list,
        'user_type': user_type,
        'search': search,
    }

    return render(request, 'admin_panel/manage_users.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def add_student(request):
    """افزودن دانشجوی جدید"""
    if request.method == 'POST':
        try:
            data = {
                'national_id': request.POST.get('national_id'),
                'first_name': request.POST.get('first_name'),
                'last_name': request.POST.get('last_name'),
                'student_id': request.POST.get('student_id'),
                'major_id': request.POST.get('major'),
                'entry_year': int(request.POST.get('entry_year')),
                'birth_date': request.POST.get('birth_date'),
                'password': request.POST.get('password', 'student123'),
            }

            student = AdminService.create_student_user(data)
            messages.success(request, f'✅ دانشجوی {student.user.get_full_name()} با موفقیت ایجاد شد.')
            return redirect('admin_panel:manage_users')
        except Exception as e:
            messages.error(request, f'❌ خطا: {str(e)}')

    majors = Major.objects.all()
    context = {'majors': majors}
    return render(request, 'admin_panel/add_student.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def add_professor(request):
    """افزودن استاد جدید"""
    if request.method == 'POST':
        try:
            data = {
                'national_id': request.POST.get('national_id'),
                'first_name': request.POST.get('first_name'),
                'last_name': request.POST.get('last_name'),
                'professor_id': request.POST.get('professor_id'),
                'department_id': request.POST.get('department'),
                'rank': request.POST.get('rank'),
                'password': request.POST.get('password', 'prof123'),
            }

            professor = AdminService.create_professor_user(data)
            messages.success(request, f'✅ استاد {professor.user.get_full_name()} با موفقیت ایجاد شد.')
            return redirect('admin_panel:manage_users')
        except Exception as e:
            messages.error(request, f'❌ خطا: {str(e)}')

    departments = Department.objects.all()
    context = {
        'departments': departments,
        'rank_choices': Professor.RANK_CHOICES,
    }
    return render(request, 'admin_panel/add_professor.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def edit_user(request, user_id):
    """ویرایش کاربر"""
    user = get_object_or_404(User, pk=user_id)

    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.is_active = request.POST.get('is_active') == 'on'
        user.save()

        messages.success(request, f'✅ اطلاعات کاربر {user.get_full_name()} بروزرسانی شد.')
        return redirect('admin_panel:manage_users')

    context = {'edit_user': user}
    return render(request, 'admin_panel/edit_user.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def reset_password(request, user_id):
    """بازنشانی رمز عبور کاربر"""
    user = get_object_or_404(User, pk=user_id)

    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        user.set_password(new_password)
        user.save()
        messages.success(request, f'✅ رمز عبور {user.get_full_name()} با موفقیت تغییر کرد.')
        return redirect('admin_panel:manage_users')

    context = {'reset_user': user}
    return render(request, 'admin_panel/reset_password.html', context)


# ==================== مدیریت دروس ====================

@login_required
@user_passes_test(is_admin, login_url='admin_login')
def manage_courses(request):
    """مدیریت دروس"""
    courses = Course.objects.all().select_related('department', 'prerequisite')

    # جستجو
    search = request.GET.get('search', '')
    if search:
        courses = courses.filter(
            models.Q(title__icontains=search) |
            models.Q(course_code__icontains=search)
        )

    context = {'courses': courses, 'search': search}
    return render(request, 'admin_panel/manage_courses.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def add_course(request):
    """ایجاد درس جدید"""
    if request.method == 'POST':
        try:
            data = {
                'course_code': request.POST.get('course_code'),
                'title': request.POST.get('title'),
                'credits': int(request.POST.get('credits')),
                'department_id': request.POST.get('department'),
                'course_type': request.POST.get('course_type', 'required'),
                'prerequisite_id': request.POST.get('prerequisite') or None,
            }

            corequisite_ids = request.POST.getlist('corequisites')
            allowed_major_ids = request.POST.getlist('allowed_majors')

            data['corequisites'] = corequisite_ids
            data['allowed_majors'] = allowed_major_ids

            course = AdminService.create_course(data)
            messages.success(request, f'✅ درس {course.title} با موفقیت ایجاد شد.')
            return redirect('admin_panel:manage_courses')
        except Exception as e:
            messages.error(request, f'❌ خطا: {str(e)}')

    departments = Department.objects.all()
    courses = Course.objects.all()  # برای انتخاب پیش‌نیاز و هم‌نیاز
    majors = Major.objects.all()

    context = {
        'departments': departments,
        'courses': courses,
        'majors': majors,
    }
    return render(request, 'admin_panel/add_course.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def edit_course(request, course_code):
    """ویرایش درس"""
    course = get_object_or_404(Course, pk=course_code)

    if request.method == 'POST':
        course.title = request.POST.get('title', course.title)
        course.credits = int(request.POST.get('credits', course.credits))
        course.department_id = request.POST.get('department', course.department_id)
        course.course_type = request.POST.get('course_type', course.course_type)
        course.prerequisite_id = request.POST.get('prerequisite') or None
        course.save()

        course.corequisites.set(request.POST.getlist('corequisites'))
        course.allowed_majors.set(request.POST.getlist('allowed_majors'))

        messages.success(request, f'✅ درس {course.title} بروزرسانی شد.')
        return redirect('admin_panel:manage_courses')

    departments = Department.objects.all()
    courses = Course.objects.exclude(pk=course_code)
    majors = Major.objects.all()

    context = {
        'edit_course': course,
        'departments': departments,
        'courses': courses,
        'majors': majors,
    }
    return render(request, 'admin_panel/edit_course.html', context)


# ==================== مدیریت ترم‌ها ====================

@login_required
@user_passes_test(is_admin, login_url='admin_login')
def manage_terms(request):
    import jdatetime

    terms = Term.objects.all().order_by('-year', '-semester')

    # اضافه کردن تاریخ‌های شمسی
    for term in terms:
        term.reg_start_fa = jdatetime.datetime.fromgregorian(datetime=term.registration_start).strftime('%Y/%m/%d')
        term.reg_end_fa = jdatetime.datetime.fromgregorian(datetime=term.registration_end).strftime('%Y/%m/%d')
        term.add_drop_start_fa = jdatetime.datetime.fromgregorian(datetime=term.add_drop_start).strftime('%Y/%m/%d')
        term.add_drop_end_fa = jdatetime.datetime.fromgregorian(datetime=term.add_drop_end).strftime('%Y/%m/%d')

    context = {'terms': terms}
    return render(request, 'admin_panel/manage_terms.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def add_term(request):
    import jdatetime
    from datetime import datetime as dt

    if request.method == 'POST':
        try:
            def parse_datetime(date_str):
                """تبدیل رشته شمسی به میلادی"""
                if not date_str or not date_str.strip():
                    return None
                date_str = date_str.strip()
                parts = date_str.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '00:00'

                y, m, d = map(int, date_part.split('-'))
                h, minute = map(int, time_part.split(':'))

                jalali_dt = jdatetime.datetime(y, m, d, h, minute)
                return jalali_dt.togregorian()

            def parse_date(date_str):
                """تبدیل رشته تاریخ شمسی به میلادی"""
                if not date_str or not date_str.strip():
                    return None
                date_str = date_str.strip()
                y, m, d = map(int, date_str.split('-'))
                jalali_d = jdatetime.date(y, m, d)
                return jalali_d.togregorian()

            data = {
                'year': int(request.POST.get('year')),
                'semester': request.POST.get('semester'),
                'registration_start': parse_datetime(request.POST.get('registration_start')),
                'registration_end': parse_datetime(request.POST.get('registration_end')),
                'add_drop_start': parse_datetime(request.POST.get('add_drop_start')),
                'add_drop_end': parse_datetime(request.POST.get('add_drop_end')),
                'term_start': parse_date(request.POST.get('term_start')),
                'term_end': parse_date(request.POST.get('term_end')),
                'max_units': int(request.POST.get('max_units', 20)),
                'min_units': int(request.POST.get('min_units', 12)),
            }

            term = AdminService.create_term(data)
            messages.success(request, f'✅ ترم {term} با موفقیت ایجاد شد.')
            return redirect('admin_panel:manage_terms')
        except Exception as e:
            messages.error(request, f'❌ خطا: {str(e)}')

    return render(request, 'admin_panel/add_term.html')

@login_required
@user_passes_test(is_admin, login_url='admin_login')
def activate_term(request, term_id):
    """فعال‌سازی ترم"""
    try:
        term = AdminService.activate_term(term_id)
        messages.success(request, f'✅ ترم {term} فعال شد.')
    except Exception as e:
        messages.error(request, f'❌ خطا: {str(e)}')

    return redirect('admin_panel:manage_terms')


# ==================== مدیریت ارائه‌ها ====================

@login_required
@user_passes_test(is_admin, login_url='admin_login')
def manage_offerings(request):
    """مدیریت ارائه‌های دروس"""
    active_term = Term.objects.filter(is_active=True).first()

    # انتخاب ترم
    term_id = request.GET.get('term_id', '')
    if term_id:
        selected_term = get_object_or_404(Term, pk=term_id)
    else:
        selected_term = active_term

    offerings = CourseOffering.objects.none()
    if selected_term:
        offerings = CourseOffering.objects.filter(
            term=selected_term
        ).select_related('course', 'professor').prefetch_related('class_groups')

    terms = Term.objects.all().order_by('-year', '-semester')

    context = {
        'offerings': offerings,
        'selected_term': selected_term,
        'terms': terms,
    }

    return render(request, 'admin_panel/manage_offerings.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def add_offering(request):
    """ایجاد ارائه جدید"""
    if request.method == 'POST':
        try:
            data = {
                'course_code': request.POST.get('course'),
                'term_id': int(request.POST.get('term')),
                'professor_id': int(request.POST.get('professor')),
                'capacity': int(request.POST.get('capacity')),
            }

            offering = AdminService.create_offering(data)
            messages.success(request, f'✅ ارائه درس با موفقیت ایجاد شد.')
            return redirect('admin_panel:manage_offerings')
        except Exception as e:
            messages.error(request, f'❌ خطا: {str(e)}')

    courses = Course.objects.all()
    terms = Term.objects.all().order_by('-year', '-semester')
    professors = Professor.objects.all().select_related('user')

    context = {
        'courses': courses,
        'terms': terms,
        'professors': professors,
    }
    return render(request, 'admin_panel/add_offering.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def manage_class_groups(request, offering_id):
    """مدیریت گروه‌های کلاسی یک ارائه"""
    offering = get_object_or_404(CourseOffering, pk=offering_id)
    class_groups = ClassGroup.objects.filter(offering=offering)

    if request.method == 'POST':
        try:
            data = {
                'offering_id': offering_id,
                'professor_id': offering.professor_id,
                'term_id': offering.term_id,
                'section_number': int(request.POST.get('section_number')),
                'day': request.POST.get('day'),
                'start_time': request.POST.get('start_time'),
                'end_time': request.POST.get('end_time'),
                'classroom': request.POST.get('classroom'),
            }

            class_group = AdminService.create_class_group(data)
            messages.success(request, f'✅ گروه کلاسی با موفقیت ایجاد شد.')
        except ValidationError as e:
            messages.error(request, f'❌ {str(e)}')
        except Exception as e:
            messages.error(request, f'❌ خطا: {str(e)}')

        return redirect('admin_panel:manage_class_groups', offering_id=offering_id)

    context = {
        'offering': offering,
        'class_groups': class_groups,
    }
    return render(request, 'admin_panel/manage_class_groups.html', context)


# ==================== گزارش‌ها ====================

@login_required
@user_passes_test(is_admin, login_url='admin_login')
def reports(request):
    """صفحه اصلی گزارش‌ها"""
    stats = AdminService.get_system_statistics()

    context = {
        'stats': stats,
    }
    return render(request, 'admin_panel/reports.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def enrollment_report(request):
    """گزارش ثبت‌نام‌ها"""
    term_id = request.GET.get('term_id', '')
    report = AdminService.get_enrollment_report(term_id if term_id else None)
    terms = Term.objects.all().order_by('-year', '-semester')

    context = {
        'report': report,
        'terms': terms,
        'selected_term_id': term_id,
    }
    return render(request, 'admin_panel/enrollment_report.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def student_report(request):
    """گزارش دانشجویان"""
    students = Student.objects.all().select_related('user', 'major')

    # فیلتر معدل
    gpa_filter = request.GET.get('gpa_filter', '')
    if gpa_filter == 'failing':
        students = students.filter(gpa__lt=12)
    elif gpa_filter == 'excellent':
        students = students.filter(gpa__gte=17)

    context = {
        'students': students,
        'gpa_filter': gpa_filter,
    }
    return render(request, 'admin_panel/student_report.html', context)


@login_required
@user_passes_test(is_admin, login_url='admin_login')
def professor_report(request):
    """گزارش اساتید"""
    professors = Professor.objects.all().select_related('user', 'department')

    # اضافه کردن آمار هر استاد
    active_term = Term.objects.filter(is_active=True).first()
    for prof in professors:
        if active_term:
            prof.student_count = Enrollment.objects.filter(
                class_group__offering__professor=prof,
                class_group__offering__term=active_term,
                status='active'
            ).count()
            prof.course_count = CourseOffering.objects.filter(
                professor=prof,
                term=active_term
            ).count()
        else:
            prof.student_count = 0
            prof.course_count = 0

    context = {
        'professors': professors,
        'active_term': active_term,
    }
    return render(request, 'admin_panel/professor_report.html', context)


# ==================== پروفایل مدیر ====================

@login_required
@user_passes_test(is_admin, login_url='admin_login')
def admin_profile(request):
    """پروفایل مدیر"""
    if request.method == 'POST':
        user = request.user
        new_password = request.POST.get('new_password')
        if new_password:
            user.set_password(new_password)
            user.save()
            messages.success(request, '✅ رمز عبور با موفقیت تغییر کرد.')

    return render(request, 'admin_panel/profile.html')