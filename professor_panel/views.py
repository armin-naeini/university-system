from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import models
from django.utils import timezone
from core.models import (
    Professor, CourseOffering, ClassGroup, Enrollment, Term, Attendance
)
from core.services import ProfessorService


def is_professor(user):
    """بررسی اینکه کاربر استاد است"""
    return user.is_authenticated and user.user_type == 'professor'


@login_required
@user_passes_test(is_professor, login_url='professor_login')
def dashboard(request):
    import jdatetime

    professor = request.user.professor_profile
    active_term = Term.objects.filter(is_active=True).first()

    context = {
        'professor': professor,
        'active_term': active_term,
    }

    if active_term:
        offerings = ProfessorService.get_professor_offerings(professor, active_term)

        total_students = Enrollment.objects.filter(
            class_group__offering__professor=professor,
            class_group__offering__term=active_term,
            status='active'
        ).count()

        # تاریخ‌های شمسی
        term_start = jdatetime.date.fromgregorian(date=active_term.term_start).strftime('%Y/%m/%d')
        term_end = jdatetime.date.fromgregorian(date=active_term.term_end).strftime('%Y/%m/%d')

        context.update({
            'offerings': offerings,
            'total_students': total_students,
            'offerings_count': offerings.count(),
            'term_start': term_start,
            'term_end': term_end,
        })

    return render(request, 'professor_panel/dashboard.html', context)

@login_required
@user_passes_test(is_professor, login_url='professor_login')
def class_roster(request, offering_id):
    """لیست دانشجویان یک کلاس"""
    professor = request.user.professor_profile
    offering = get_object_or_404(
        CourseOffering,
        pk=offering_id,
        professor=professor
    )

    # دریافت تمام ثبت‌نام‌های فعال
    enrollments = Enrollment.objects.filter(
        class_group__offering=offering,
        status='active'
    ).select_related(
        'student__user',
        'class_group'
    ).order_by('class_group__section_number', 'student__student_id')

    # آمار حضور و غیاب
    attendance_report = ProfessorService.get_attendance_report(offering)

    context = {
        'offering': offering,
        'enrollments': enrollments,
        'attendance_report': attendance_report,
    }

    return render(request, 'professor_panel/class_roster.html', context)


@login_required
@user_passes_test(is_professor, login_url='professor_login')
def submit_grades(request, offering_id):
    """ثبت نمرات"""
    professor = request.user.professor_profile
    offering = get_object_or_404(
        CourseOffering,
        pk=offering_id,
        professor=professor
    )

    if request.method == 'POST':
        grades_dict = {}

        for enrollment in Enrollment.objects.filter(
                class_group__offering=offering,
                status='active'
        ):
            grade_key = f'grade_{enrollment.pk}'
            if grade_key in request.POST and request.POST[grade_key].strip():
                try:
                    grade = float(request.POST[grade_key])
                    if 0 <= grade <= 20:
                        grades_dict[enrollment.pk] = grade
                except ValueError:
                    messages.warning(
                        request,
                        f'نمره {request.POST[grade_key]} برای دانشجوی '
                        f'{enrollment.student.user.get_full_name()} معتبر نیست.'
                    )

        if grades_dict:
            updated = ProfessorService.submit_grades(offering, grades_dict)
            messages.success(request, f'✅ نمرات {updated} دانشجو با موفقیت ثبت شد.')
        else:
            messages.warning(request, 'هیچ نمره‌ای ثبت نشد.')

        return redirect('professor_panel:class_roster', offering_id=offering_id)

    # GET: نمایش فرم ثبت نمرات
    enrollments = Enrollment.objects.filter(
        class_group__offering=offering,
        status='active'
    ).select_related(
        'student__user',
        'class_group'
    ).order_by('class_group__section_number', 'student__student_id')

    context = {
        'offering': offering,
        'enrollments': enrollments,
    }

    return render(request, 'professor_panel/submit_grades.html', context)


@login_required
@user_passes_test(is_professor, login_url='professor_login')
def attendance(request, offering_id):
    import jdatetime

    professor = request.user.professor_profile
    offering = get_object_or_404(
        CourseOffering,
        pk=offering_id,
        professor=professor
    )

    if request.method == 'POST':
        date_str = request.POST.get('date', '').strip()
        if not date_str:
            messages.error(request, 'لطفاً تاریخ را وارد کنید.')
            return redirect('professor_panel:attendance', offering_id=offering_id)

        try:
            # تبدیل تاریخ شمسی به میلادی
            y, m, d = map(int, date_str.split('-'))
            gregorian_date = jdatetime.date(y, m, d).togregorian()
        except Exception as e:
            messages.error(request, f'فرمت تاریخ نامعتبر است. از فرمت YYYY-MM-DD استفاده کنید. خطا: {e}')
            return redirect('professor_panel:attendance', offering_id=offering_id)

        attendance_dict = {}
        for enrollment in Enrollment.objects.filter(
                class_group__offering=offering,
                status='active'
        ):
            status_key = f'attendance_{enrollment.pk}'
            attendance_dict[enrollment.pk] = request.POST.get(status_key, 'present')

        updated = ProfessorService.submit_attendance(offering, gregorian_date, attendance_dict)
        messages.success(request, f'✅ حضور و غیاب {updated} دانشجو برای تاریخ {date_str} ثبت شد.')
        return redirect('professor_panel:attendance', offering_id=offering_id)

    # GET
    enrollments = Enrollment.objects.filter(
        class_group__offering=offering,
        status='active'
    ).select_related('student__user', 'class_group').order_by('student__student_id')

    # تاریخ‌های ثبت شده
    attendance_dates = Attendance.objects.filter(
        enrollment__class_group__offering=offering
    ).values_list('date', flat=True).distinct().order_by('-date')[:10]

    attendance_dates_fa = []
    for d in attendance_dates:
        try:
            shamsi = jdatetime.date.fromgregorian(date=d).strftime('%Y-%m-%d')
            attendance_dates_fa.append(shamsi)
        except:
            pass

    # تاریخ امروز شمسی
    today_shamsi = jdatetime.date.fromgregorian(date=timezone.now().date()).strftime('%Y-%m-%d')

    context = {
        'offering': offering,
        'enrollments': enrollments,
        'attendance_dates': attendance_dates_fa,
        'today': today_shamsi,
    }

    return render(request, 'professor_panel/attendance.html', context)

@login_required
@user_passes_test(is_professor, login_url='professor_login')
def attendance_report(request, offering_id):
    import jdatetime

    professor = request.user.professor_profile
    offering = get_object_or_404(
        CourseOffering,
        pk=offering_id,
        professor=professor
    )

    report = ProfessorService.get_attendance_report(offering)

    attendance_dates = Attendance.objects.filter(
        enrollment__class_group__offering=offering
    ).values_list('date', flat=True).distinct().order_by('date')

    attendance_dates_fa = []
    for d in attendance_dates:
        try:
            shamsi = jdatetime.date.fromgregorian(date=d).strftime('%m/%d')
            attendance_dates_fa.append(shamsi)
        except:
            attendance_dates_fa.append(str(d))

    attendance_table = []
    for enrollment in Enrollment.objects.filter(
            class_group__offering=offering,
            status='active'
    ).select_related('student__user', 'class_group'):
        row = {
            'enrollment': enrollment,
            'student': enrollment.student,
            'records': []
        }

        for date in attendance_dates:
            try:
                att = Attendance.objects.get(enrollment=enrollment, date=date)
                row['records'].append(att.status)
            except Attendance.DoesNotExist:
                row['records'].append(None)

        attendance_table.append(row)

    context = {
        'offering': offering,
        'report': report,
        'attendance_dates': attendance_dates_fa,
        'attendance_table': attendance_table,
    }

    return render(request, 'professor_panel/attendance_report.html', context)


@login_required
@user_passes_test(is_professor, login_url='professor_login')
def grade_report(request, offering_id):
    professor = request.user.professor_profile
    offering = get_object_or_404(
        CourseOffering,
        pk=offering_id,
        professor=professor
    )

    enrollments = Enrollment.objects.filter(
        class_group__offering=offering
    ).select_related('student__user', 'class_group').order_by('-grade')

    # آمار نمرات
    grades = [e.grade for e in enrollments if e.grade is not None]
    avg_grade = sum(grades) / len(grades) if grades else 0
    passed = sum(1 for g in grades if g >= 10)
    failed = len(grades) - passed
    no_grade = sum(1 for e in enrollments if e.grade is None)

    # توزیع نمرات
    grade_distribution = {
        'excellent': sum(1 for g in grades if 17 <= g <= 20),
        'good': sum(1 for g in grades if 14 <= g < 17),
        'average': sum(1 for g in grades if 12 <= g < 14),
        'weak': sum(1 for g in grades if 10 <= g < 12),
        'failed': sum(1 for g in grades if g < 10),
        'no_grade': no_grade,
    }

    context = {
        'offering': offering,
        'enrollments': enrollments,
        'avg_grade': round(avg_grade, 2),
        'passed_count': passed,
        'failed_count': failed,
        'total_count': len(grades) + no_grade,
        'grade_distribution': grade_distribution,
    }

    return render(request, 'professor_panel/grade_report.html', context)