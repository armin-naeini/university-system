from django.db import transaction, models
from django.utils import timezone
from django.core.exceptions import ValidationError
from .models import Student, CourseOffering, ClassGroup, Enrollment, Term, Professor, Course


class EnrollmentService:
    """سرویس ثبت‌نام و انتخاب واحد"""

    @staticmethod
    @transaction.atomic
    def enroll_student(student, class_group_id):
        """
        ثبت‌نام دانشجو در یک کلاس با بررسی تمام قوانین
        """
        class_group = ClassGroup.objects.select_related(
            'offering__course',
            'offering__term',
            'offering__course__prerequisite'
        ).prefetch_related(
            'offering__course__corequisites'
        ).get(pk=class_group_id)

        offering = class_group.offering
        term = offering.term
        course = offering.course

        # ۱. بررسی فعال بودن ترم
        if not term.is_active:
            raise ValidationError('این ترم فعال نیست.')

        # ۲. بررسی بازه انتخاب واحد
        now = timezone.now()
        if not (term.registration_start <= now <= term.registration_end):
            raise ValidationError(
                f'بازه انتخاب واحد ({term.registration_start.strftime("%Y/%m/%d")} تا '
                f'{term.registration_end.strftime("%Y/%m/%d")}) به پایان رسیده است.'
            )

        # ۳. بررسی ظرفیت کلاس
        if offering.enrollment_count >= offering.capacity:
            raise ValidationError('ظرفیت این کلاس تکمیل شده است.')

        # ۴. بررسی پیش‌نیاز
        if course.prerequisite:
            passed = Enrollment.objects.filter(
                student=student,
                class_group__offering__course=course.prerequisite,
                status='completed',
                grade__gte=10
            ).exists()
            if not passed:
                raise ValidationError(
                    f'شما باید پیش‌نیاز "{course.prerequisite.title}" را با نمره قبولی گذرانده باشید.'
                )

        # ۵. بررسی هم‌نیازها
        corequisites = course.corequisites.all()
        for coreq in corequisites:
            # یا قبلاً گذرانده یا در همین ترم ثبت‌نام فعال دارد
            passed = Enrollment.objects.filter(
                student=student,
                class_group__offering__course=coreq,
                status='completed',
                grade__gte=10
            ).exists()

            active_enroll = Enrollment.objects.filter(
                student=student,
                class_group__offering__course=coreq,
                class_group__offering__term=term,
                status='active'
            ).exists()

            if not (passed or active_enroll):
                raise ValidationError(
                    f'هم‌نیاز "{coreq.title}" باید هم‌زمان با این درس اخذ شود یا قبلاً گذرانده شده باشد.'
                )

        # ۶. بررسی رشته مجاز
        if course.allowed_majors.exists():
            if student.major not in course.allowed_majors.all():
                raise ValidationError('این درس برای رشته شما مجاز نیست.')

        # ۷. بررسی تداخل زمانی
        existing_enrollments = Enrollment.objects.filter(
            student=student,
            status='active',
            class_group__offering__term=term
        ).select_related('class_group')

        for enr in existing_enrollments:
            if enr.class_group.day == class_group.day:
                if (class_group.start_time < enr.class_group.end_time and
                        class_group.end_time > enr.class_group.start_time):
                    raise ValidationError(
                        f'تداخل زمانی با درس "{enr.class_group.offering.course.title}" '
                        f'({enr.class_group.get_day_display()} '
                        f'{enr.class_group.start_time.strftime("%H:%M")}-'
                        f'{enr.class_group.end_time.strftime("%H:%M")})'
                    )

        # ۸. بررسی سقف واحد
        current_credits = Enrollment.objects.filter(
            student=student,
            status='active',
            class_group__offering__term=term
        ).aggregate(
            total=models.Sum('class_group__offering__course__credits')
        )['total'] or 0

        if current_credits + course.credits > term.max_units:
            raise ValidationError(
                f'با افزودن این درس، تعداد واحدهای شما به {current_credits + course.credits} می‌رسد '
                f'که بیش از سقف مجاز {term.max_units} واحد است.'
            )

        # ۹. بررسی ثبت‌نام تکراری
        if Enrollment.objects.filter(
                student=student,
                class_group__offering__course=course,
                class_group__offering__term=term
        ).exists():
            raise ValidationError('شما قبلاً این درس را انتخاب کرده‌اید.')

        # ✅ ثبت‌نام نهایی
        enrollment = Enrollment.objects.create(
            student=student,
            class_group=class_group,
            status='active'
        )

        # به‌روزرسانی تعداد ثبت‌نامی‌ها
        CourseOffering.objects.filter(pk=offering.pk).update(
            enrollment_count=models.F('enrollment_count') + 1
        )

        return enrollment

    @staticmethod
    @transaction.atomic
    def drop_course(enrollment_id, student):
        """
        حذف یک درس
        """
        enrollment = Enrollment.objects.select_related(
            'class_group__offering__term',
            'class_group__offering__course'
        ).get(
            pk=enrollment_id,
            student=student,
            status='active'
        )

        term = enrollment.class_group.offering.term

        # بررسی بازه حذف و اضافه
        now = timezone.now()
        if not (term.add_drop_start <= now <= term.add_drop_end):
            raise ValidationError('بازه حذف و اضافه به پایان رسیده است.')

        # حذف درس
        enrollment.status = 'dropped'
        enrollment.save()

        # کاهش تعداد ثبت‌نامی
        CourseOffering.objects.filter(
            pk=enrollment.class_group.offering.pk
        ).update(
            enrollment_count=models.F('enrollment_count') - 1
        )

        return enrollment

class ProfessorService:
    """سرویس‌های مربوط به استاد"""

    @staticmethod
    def get_professor_offerings(professor, term=None):
        """دریافت دروس ارائه‌شده استاد"""
        if term is None:
            term = Term.objects.filter(is_active=True).first()

        if not term:
            return CourseOffering.objects.none()

        return CourseOffering.objects.filter(
            professor=professor,
            term=term
        ).select_related('course').prefetch_related('class_groups')

    @staticmethod
    @transaction.atomic
    def submit_grades(offering, grades_dict):
        """
        ثبت نمرات دانشجویان
        grades_dict: {enrollment_id: grade}
        """
        updated_count = 0

        for enrollment_id, grade in grades_dict.items():
            try:
                enrollment = Enrollment.objects.get(
                    pk=enrollment_id,
                    class_group__offering=offering,
                    status='active'
                )

                if grade is not None:
                    enrollment.grade = grade
                    enrollment.status = 'completed'
                    enrollment.save()
                    updated_count += 1

            except Enrollment.DoesNotExist:
                continue

        # به‌روزرسانی معدل دانشجویان
        ProfessorService._update_students_gpa(offering)

        return updated_count

    @staticmethod
    def _update_students_gpa(offering):
        """به‌روزرسانی معدل دانشجویان پس از ثبت نمرات"""
        enrollments = Enrollment.objects.filter(
            class_group__offering=offering,
            status='completed'
        ).select_related('student')

        for enrollment in enrollments:
            student = enrollment.student
            # محاسبه معدل کل
            all_grades = Enrollment.objects.filter(
                student=student,
                status='completed',
                grade__isnull=False
            ).values_list('grade', flat=True)

            if all_grades:
                student.gpa = round(sum(all_grades) / len(all_grades), 2)
                student.save()

    @staticmethod
    @transaction.atomic
    def submit_attendance(offering, date, attendance_dict):
        """
        ثبت حضور و غیاب
        attendance_dict: {enrollment_id: status}
        """
        from .models import Attendance

        updated_count = 0

        for enrollment_id, status in attendance_dict.items():
            try:
                enrollment = Enrollment.objects.get(
                    pk=enrollment_id,
                    class_group__offering=offering,
                    status='active'
                )

                attendance, created = Attendance.objects.update_or_create(
                    enrollment=enrollment,
                    date=date,
                    defaults={'status': status}
                )
                updated_count += 1

            except Enrollment.DoesNotExist:
                continue

        return updated_count

    @staticmethod
    def get_attendance_report(offering):
        """دریافت گزارش حضور و غیاب"""
        from .models import Attendance
        from django.db.models import Count, Q

        enrollments = Enrollment.objects.filter(
            class_group__offering=offering,
            status='active'
        ).select_related('student')

        report = []
        for enrollment in enrollments:
            total_sessions = Attendance.objects.filter(
                enrollment=enrollment
            ).count()

            absent_count = Attendance.objects.filter(
                enrollment=enrollment,
                status='absent'
            ).count()

            late_count = Attendance.objects.filter(
                enrollment=enrollment,
                status='late'
            ).count()

            report.append({
                'enrollment': enrollment,
                'student': enrollment.student,
                'total_sessions': total_sessions,
                'absent_count': absent_count,
                'late_count': late_count,
                'attendance_percentage': round(
                    ((total_sessions - absent_count) / total_sessions * 100)
                    if total_sessions > 0 else 100, 1
                ),
            })

        return report

class AdminService:
    """سرویس‌های مدیریتی"""

    @staticmethod
    def get_system_statistics():
        """دریافت آمار کلی سیستم"""
        from django.db.models import Count, Sum, Avg

        active_term = Term.objects.filter(is_active=True).first()

        stats = {
            'total_students': Student.objects.count(),
            'total_professors': Professor.objects.count(),
            'total_courses': Course.objects.count(),
            'total_terms': Term.objects.count(),
            'active_term': active_term,
        }

        if active_term:
            # آمار ترم جاری
            offerings = CourseOffering.objects.filter(term=active_term)
            total_enrollments = Enrollment.objects.filter(
                class_group__offering__term=active_term,
                status='active'
            ).count()

            # دروس با ظرفیت تکمیل
            full_courses = []
            for offering in offerings:
                if offering.enrollment_count >= offering.capacity:
                    full_courses.append(offering.course.title)

            # دروس با ثبت‌نام کم (زیر ۲۵٪ ظرفیت)
            low_enrollment = []
            for offering in offerings:
                fill_percentage = (offering.enrollment_count / offering.capacity * 100) if offering.capacity > 0 else 0
                if offering.enrollment_count > 0 and fill_percentage < 25:
                    low_enrollment.append({
                        'course': offering.course.title,
                        'count': offering.enrollment_count,
                        'capacity': offering.capacity,
                        'percentage': round(fill_percentage, 1)
                    })

            stats.update({
                'active_offerings': offerings.count(),
                'total_enrollments': total_enrollments,
                'full_courses': full_courses,
                'full_courses_count': len(full_courses),
                'low_enrollment': low_enrollment,
                'low_enrollment_count': len(low_enrollment),
            })

        return stats

    @staticmethod
    @transaction.atomic
    def create_term(data):
        """ایجاد ترم جدید"""
        term = Term.objects.create(
            year=data['year'],
            semester=data['semester'],
            registration_start=data['registration_start'],
            registration_end=data['registration_end'],
            add_drop_start=data['add_drop_start'],
            add_drop_end=data['add_drop_end'],
            term_start=data['term_start'],
            term_end=data['term_end'],
            max_units=data.get('max_units', 20),
            min_units=data.get('min_units', 12),
            is_active=False  # ترم جدید غیرفعال است
        )
        return term

    @staticmethod
    @transaction.atomic
    def activate_term(term_id):
        """فعال‌سازی یک ترم (و غیرفعال کردن سایر ترم‌ها)"""
        # غیرفعال کردن همه ترم‌ها
        Term.objects.filter(is_active=True).update(is_active=False)

        # فعال کردن ترم مورد نظر
        term = Term.objects.get(pk=term_id)
        term.is_active = True
        term.save()

        return term

    @staticmethod
    @transaction.atomic
    def create_course(data):
        """ایجاد درس جدید"""
        corequisite_ids = data.pop('corequisites', [])
        allowed_major_ids = data.pop('allowed_majors', [])

        course = Course.objects.create(**data)

        if corequisite_ids:
            course.corequisites.set(corequisite_ids)
        if allowed_major_ids:
            course.allowed_majors.set(allowed_major_ids)

        return course

    @staticmethod
    @transaction.atomic
    def create_offering(data):
        """ایجاد ارائه درس جدید"""
        offering = CourseOffering.objects.create(
            course_id=data['course_code'],
            term_id=data['term_id'],
            professor_id=data['professor_id'],
            capacity=data['capacity']
        )
        return offering

    @staticmethod
    @transaction.atomic
    def create_class_group(data):
        """ایجاد گروه کلاسی جدید"""
        # بررسی تداخل زمانی استاد
        existing_classes = ClassGroup.objects.filter(
            offering__professor_id=data['professor_id'],
            day=data['day'],
            offering__term_id=data['term_id']
        )

        for existing in existing_classes:
            if (data['start_time'] < existing.end_time and
                    data['end_time'] > existing.start_time):
                raise ValidationError(
                    f'استاد در این بازه زمانی کلاس دیگری دارد: '
                    f'{existing.offering.course.title}'
                )

        class_group = ClassGroup.objects.create(
            offering_id=data['offering_id'],
            section_number=data['section_number'],
            day=data['day'],
            start_time=data['start_time'],
            end_time=data['end_time'],
            classroom=data['classroom']
        )
        return class_group

    @staticmethod
    @transaction.atomic
    def create_student_user(data):
        """ایجاد کاربر دانشجو"""
        from accounts.models import User

        # ایجاد کاربر
        user = User.objects.create_user(
            username=data['national_id'],
            password=data.get('password', 'student123'),
            first_name=data['first_name'],
            last_name=data['last_name'],
            national_id=data['national_id'],
            user_type='student'
        )

        # ایجاد پروفایل دانشجو
        student = Student.objects.create(
            user=user,
            student_id=data['student_id'],
            major_id=data['major_id'],
            entry_year=data['entry_year'],
            birth_date=data['birth_date']
        )

        return student

    @staticmethod
    @transaction.atomic
    def create_professor_user(data):
        """ایجاد کاربر استاد"""
        from accounts.models import User

        user = User.objects.create_user(
            username=data['national_id'],
            password=data.get('password', 'prof123'),
            first_name=data['first_name'],
            last_name=data['last_name'],
            national_id=data['national_id'],
            user_type='professor'
        )

        professor = Professor.objects.create(
            user=user,
            professor_id=data['professor_id'],
            department_id=data['department_id'],
            rank=data['rank']
        )

        return professor

    @staticmethod
    def get_enrollment_report(term_id=None):
        """گزارش ثبت‌نام‌ها"""
        if term_id:
            offerings = CourseOffering.objects.filter(term_id=term_id)
        else:
            active_term = Term.objects.filter(is_active=True).first()
            if not active_term:
                return []
            offerings = CourseOffering.objects.filter(term=active_term)

        report = []
        for offering in offerings.select_related('course', 'professor'):
            fill_percentage = (offering.enrollment_count / offering.capacity * 100) if offering.capacity > 0 else 0
            report.append({
                'course_code': offering.course.course_code,
                'course_title': offering.course.title,
                'professor': offering.professor.user.get_full_name(),
                'capacity': offering.capacity,
                'enrolled': offering.enrollment_count,
                'available': offering.available_seats,
                'fill_percentage': round(fill_percentage, 1),
                'status': 'تکمیل' if offering.enrollment_count >= offering.capacity else 'باز'
            })

        return report