from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from core.models import (
    Student, CourseOffering, ClassGroup, Enrollment, Term, Course
)
from core.services import EnrollmentService


def is_student(user):
    """بررسی اینکه کاربر دانشجو است"""
    return user.is_authenticated and user.user_type == 'student'


@login_required
@user_passes_test(is_student, login_url='student_login')
def dashboard(request):
    """داشبورد دانشجو"""
    student = request.user.student_profile
    active_term = Term.objects.filter(is_active=True).first()

    context = {
        'student': student,
        'active_term': active_term,
    }

    if active_term:
        # دریافت دروس ثبت‌نام شده در ترم جاری
        current_enrollments = Enrollment.objects.filter(
            student=student,
            class_group__offering__term=active_term,
            status='active'
        ).select_related(
            'class_group__offering__course',
            'class_group__offering__professor'
        )

        # محاسبه تعداد واحدها
        total_credits = current_enrollments.aggregate(
            total=models.Sum('class_group__offering__course__credits')
        )['total'] or 0

        # بررسی وضعیت انتخاب واحد
        now = timezone.now()
        is_registration_open = (
                active_term.registration_start <= now <= active_term.registration_end
        )
        is_add_drop_open = (
                active_term.add_drop_start <= now <= active_term.add_drop_end
        )

        context.update({
            'enrollments': current_enrollments,
            'total_credits': total_credits,
            'max_units': active_term.max_units,
            'min_units': active_term.min_units,
            'is_registration_open': is_registration_open,
            'is_add_drop_open': is_add_drop_open,
        })

    return render(request, 'student_panel/dashboard.html', context)


@login_required
@user_passes_test(is_student, login_url='student_login')
def course_list(request):
    """لیست دروس قابل انتخاب"""
    student = request.user.student_profile
    active_term = get_object_or_404(Term, is_active=True)

    # بررسی باز بودن انتخاب واحد
    now = timezone.now()
    is_registration_open = (
            active_term.registration_start <= now <= active_term.registration_end
    )

    # دریافت تمام ارائه‌های ترم جاری
    offerings = CourseOffering.objects.filter(
        term=active_term
    ).select_related(
        'course',
        'professor',
        'course__prerequisite'
    ).prefetch_related(
        'class_groups',
        'course__corequisites'
    ).order_by('course__department', 'course__course_code')

    # اضافه کردن اطلاعات اضافی برای هر ارائه
    for offering in offerings:
        offering.available_seats_count = offering.available_seats
        offering.is_full = offering.enrollment_count >= offering.capacity

        # بررسی اینکه دانشجو قبلاً این درس رو گرفته یا نه
        offering.already_taken = Enrollment.objects.filter(
            student=student,
            class_group__offering__course=offering.course,
            class_group__offering__term=active_term
        ).exists()

        # بررسی پیش‌نیاز
        if offering.course.prerequisite:
            offering.prerequisite_passed = Enrollment.objects.filter(
                student=student,
                class_group__offering__course=offering.course.prerequisite,
                status='completed',
                grade__gte=10
            ).exists()
        else:
            offering.prerequisite_passed = True

        # بررسی رشته مجاز
        if offering.course.allowed_majors.exists():
            offering.major_allowed = student.major in offering.course.allowed_majors.all()
        else:
            offering.major_allowed = True

    # دروس ثبت‌نام شده فعلی
    current_enrollments = Enrollment.objects.filter(
        student=student,
        class_group__offering__term=active_term,
        status='active'
    )

    total_credits = current_enrollments.aggregate(
        total=models.Sum('class_group__offering__course__credits')
    )['total'] or 0

    context = {
        'offerings': offerings,
        'active_term': active_term,
        'student': student,
        'is_registration_open': is_registration_open,
        'current_enrollments': current_enrollments,
        'total_credits': total_credits,
        'max_units': active_term.max_units,
    }

    return render(request, 'student_panel/course_list.html', context)


@login_required
@user_passes_test(is_student, login_url='student_login')
def enroll_course(request, class_group_id):
    """ثبت‌نام در یک کلاس"""
    student = request.user.student_profile

    if request.method == 'POST':
        try:
            enrollment = EnrollmentService.enroll_student(student, class_group_id)
            messages.success(
                request,
                f'✅ درس "{enrollment.class_group.offering.course.title}" '
                f'با موفقیت به برنامه شما اضافه شد.'
            )
        except ValidationError as e:
            messages.error(request, f'❌ {str(e)}')
        except Exception as e:
            messages.error(request, '❌ خطایی رخ داده است. لطفاً دوباره تلاش کنید.')

    return redirect('student_panel:course_list')


@login_required
@user_passes_test(is_student, login_url='student_login')
def drop_course(request, enrollment_id):
    """حذف یک درس"""
    student = request.user.student_profile

    if request.method == 'POST':
        try:
            enrollment = EnrollmentService.drop_course(enrollment_id, student)
            messages.success(
                request,
                f'✅ درس "{enrollment.class_group.offering.course.title}" '
                f'با موفقیت از برنامه شما حذف شد.'
            )
        except ValidationError as e:
            messages.error(request, f'❌ {str(e)}')
        except Exception as e:
            messages.error(request, '❌ خطایی رخ داده است. لطفاً دوباره تلاش کنید.')

    return redirect('student_panel:dashboard')


@login_required
@user_passes_test(is_student, login_url='student_login')
def weekly_schedule(request):
    """برنامه هفتگی دانشجو"""
    student = request.user.student_profile
    active_term = Term.objects.filter(is_active=True).first()

    if not active_term:
        messages.warning(request, 'ترم فعالی وجود ندارد.')
        return redirect('student_panel:dashboard')

    # دریافت دروس ثبت‌نام شده
    enrollments = Enrollment.objects.filter(
        student=student,
        status='active',
        class_group__offering__term=active_term
    ).select_related(
        'class_group',
        'class_group__offering__course',
        'class_group__offering__professor'
    ).order_by('class_group__day', 'class_group__start_time')

    # ساختاردهی برنامه بر اساس روز
    days = ['saturday', 'sunday', 'monday', 'tuesday', 'wednesday']
    days_farsi = ['شنبه', 'یکشنبه', 'دوشنبه', 'سه‌شنبه', 'چهارشنبه']

    schedule = {}
    for day, day_fa in zip(days, days_farsi):
        schedule[day] = {
            'name': day_fa,
            'classes': []
        }

    for enrollment in enrollments:
        day = enrollment.class_group.day
        schedule[day]['classes'].append({
            'enrollment_id': enrollment.pk,
            'course_name': enrollment.class_group.offering.course.title,
            'course_code': enrollment.class_group.offering.course.course_code,
            'professor': enrollment.class_group.offering.professor.user.get_full_name(),
            'time': f"{enrollment.class_group.start_time.strftime('%H:%M')} - {enrollment.class_group.end_time.strftime('%H:%M')}",
            'classroom': enrollment.class_group.classroom,
            'credits': enrollment.class_group.offering.course.credits,
            'section': enrollment.class_group.section_number,
        })

    # محاسبه زمان‌های اشغال شده برای نمایش گرافیکی
    time_slots = []
    for hour in range(8, 20):  # ۸ صبح تا ۸ شب
        time_slots.append(f"{hour:02d}:00")
        time_slots.append(f"{hour:02d}:30")

    total_credits = enrollments.aggregate(
        total=models.Sum('class_group__offering__course__credits')
    )['total'] or 0

    context = {
        'schedule': schedule,
        'days_farsi': days_farsi,
        'days': days,
        'time_slots': time_slots,
        'total_credits': total_credits,
        'active_term': active_term,
        'enrollments': enrollments,
    }

    return render(request, 'student_panel/weekly_schedule.html', context)


@login_required
@user_passes_test(is_student, login_url='student_login')
def transcript(request):
    """کارنامه تحصیلی"""
    student = request.user.student_profile

    # دریافت تمام ثبت‌نام‌های گذشته (گروه‌بندی بر اساس ترم)
    enrollments = Enrollment.objects.filter(
        student=student
    ).select_related(
        'class_group__offering__course',
        'class_group__offering__term'
    ).order_by('-class_group__offering__term__year',
               '-class_group__offering__term__semester')

    # گروه‌بندی بر اساس ترم
    from itertools import groupby
    from operator import attrgetter

    # مرتب‌سازی و گروه‌بندی
    enrollments_sorted = sorted(
        enrollments,
        key=lambda e: (e.class_group.offering.term.term_code),
        reverse=True
    )

    terms_data = []
    for term_code, group in groupby(
            enrollments_sorted,
            key=lambda e: e.class_group.offering.term.term_code
    ):
        term_enrollments = list(group)
        term = term_enrollments[0].class_group.offering.term

        # محاسبه معدل ترم
        term_grades = [e.grade for e in term_enrollments
                       if e.grade is not None and e.status == 'completed']
        term_gpa = sum(term_grades) / len(term_grades) if term_grades else 0

        # محاسبه واحدهای گذرانده
        term_credits_passed = sum(
            e.class_group.offering.course.credits
            for e in term_enrollments
            if e.status == 'completed' and e.grade and e.grade >= 10
        )

        terms_data.append({
            'term': term,
            'enrollments': term_enrollments,
            'term_gpa': round(term_gpa, 2),
            'credits_passed': term_credits_passed,
            'total_credits': sum(
                e.class_group.offering.course.credits for e in term_enrollments
            ),
        })

    # محاسبه کل واحدهای گذرانده
    total_credits_passed = sum(t['credits_passed'] for t in terms_data)

    context = {
        'student': student,
        'terms_data': terms_data,
        'total_credits_passed': total_credits_passed,
    }

    return render(request, 'student_panel/transcript.html', context)