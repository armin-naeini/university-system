from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings


class Department(models.Model):
    """گروه‌های آموزشی"""
    name = models.CharField(max_length=100, verbose_name='نام گروه')
    code = models.CharField(max_length=10, unique=True, verbose_name='کد گروه')

    class Meta:
        verbose_name = 'گروه آموزشی'
        verbose_name_plural = 'گروه‌های آموزشی'

    def __str__(self):
        return self.name


class Major(models.Model):
    """رشته‌های تحصیلی"""
    name = models.CharField(max_length=100, verbose_name='نام رشته')
    code = models.CharField(max_length=10, unique=True, verbose_name='کد رشته')
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='majors',
        verbose_name='گروه آموزشی'
    )

    class Meta:
        verbose_name = 'رشته تحصیلی'
        verbose_name_plural = 'رشته‌های تحصیلی'

    def __str__(self):
        return f"{self.name} ({self.code})"


class Student(models.Model):
    """دانشجو"""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='student_profile',
        verbose_name='کاربر'
    )
    student_id = models.CharField(
        max_length=10,
        unique=True,
        verbose_name='شماره دانشجویی'
    )
    major = models.ForeignKey(
        Major,
        on_delete=models.CASCADE,
        related_name='students',
        verbose_name='رشته'
    )
    entry_year = models.IntegerField(verbose_name='سال ورود')
    birth_date = models.DateField(verbose_name='تاریخ تولد')
    gpa = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(20.0)],
        verbose_name='معدل کل'
    )

    class Meta:
        verbose_name = 'دانشجو'
        verbose_name_plural = 'دانشجویان'

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.student_id})"


class Professor(models.Model):
    """استاد"""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='professor_profile',
        verbose_name='کاربر'
    )
    professor_id = models.CharField(
        max_length=10,
        unique=True,
        verbose_name='کد استادی'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='professors',
        verbose_name='گروه آموزشی'
    )
    RANK_CHOICES = (
        ('instructor', 'مربی'),
        ('assistant_prof', 'استادیار'),
        ('associate_prof', 'دانشیار'),
        ('full_prof', 'استاد'),
    )
    rank = models.CharField(
        max_length=20,
        choices=RANK_CHOICES,
        verbose_name='مرتبه علمی'
    )

    class Meta:
        verbose_name = 'استاد'
        verbose_name_plural = 'اساتید'

    def __str__(self):
        return f"دکتر {self.user.get_full_name()}"


class Course(models.Model):
    """درس"""
    course_code = models.CharField(
        max_length=10,
        primary_key=True,
        verbose_name='کد درس'
    )
    title = models.CharField(max_length=200, verbose_name='نام درس')
    credits = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(4)],
        verbose_name='تعداد واحد'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='courses',
        verbose_name='گروه ارائه‌دهنده'
    )
    COURSE_TYPE_CHOICES = (
        ('required', 'الزامی'),
        ('elective', 'اختیاری'),
        ('general', 'عمومی'),
    )
    course_type = models.CharField(
        max_length=10,
        choices=COURSE_TYPE_CHOICES,
        default='required',
        verbose_name='نوع درس'
    )
    prerequisite = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='required_for',
        verbose_name='پیش‌نیاز'
    )
    corequisites = models.ManyToManyField(
        'self',
        symmetrical=True,
        blank=True,
        verbose_name='هم‌نیازها'
    )
    allowed_majors = models.ManyToManyField(
        Major,
        blank=True,
        verbose_name='رشته‌های مجاز'
    )

    class Meta:
        verbose_name = 'درس'
        verbose_name_plural = 'دروس'

    def __str__(self):
        return f"{self.title} ({self.course_code})"


class Term(models.Model):
    """ترم تحصیلی"""
    SEMESTER_CHOICES = (
        ('1', 'نیم‌سال اول'),
        ('2', 'نیم‌سال دوم'),
        ('3', 'تابستان'),
    )
    year = models.IntegerField(verbose_name='سال تحصیلی')
    semester = models.CharField(
        max_length=1,
        choices=SEMESTER_CHOICES,
        verbose_name='نیم‌سال'
    )
    term_code = models.CharField(
        max_length=10,
        unique=True,
        verbose_name='کد ترم'
    )
    registration_start = models.DateTimeField(
        verbose_name='شروع انتخاب واحد'
    )
    registration_end = models.DateTimeField(
        verbose_name='پایان انتخاب واحد'
    )
    add_drop_start = models.DateTimeField(
        verbose_name='شروع حذف و اضافه'
    )
    add_drop_end = models.DateTimeField(
        verbose_name='پایان حذف و اضافه'
    )
    term_start = models.DateField(verbose_name='شروع ترم')
    term_end = models.DateField(verbose_name='پایان ترم')
    is_active = models.BooleanField(
        default=False,
        verbose_name='ترم فعال'
    )
    max_units = models.IntegerField(
        default=20,
        verbose_name='حداکثر واحد'
    )
    min_units = models.IntegerField(
        default=12,
        verbose_name='حداقل واحد'
    )

    class Meta:
        verbose_name = 'ترم تحصیلی'
        verbose_name_plural = 'ترم‌های تحصیلی'
        unique_together = [['year', 'semester']]

    def save(self, *args, **kwargs):
        if not self.term_code:
            self.term_code = f"{self.year}-{self.semester}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_semester_display()} {self.year}"


class CourseOffering(models.Model):
    """ارائه درس در ترم"""
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='offerings',
        verbose_name='درس'
    )
    term = models.ForeignKey(
        Term,
        on_delete=models.CASCADE,
        related_name='offerings',
        verbose_name='ترم'
    )
    professor = models.ForeignKey(
        Professor,
        on_delete=models.CASCADE,
        related_name='offerings',
        verbose_name='استاد'
    )
    capacity = models.IntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='ظرفیت کل'
    )
    enrollment_count = models.IntegerField(
        default=0,
        verbose_name='تعداد ثبت‌نامی'
    )

    class Meta:
        verbose_name = 'ارائه درس'
        verbose_name_plural = 'ارائه‌های دروس'
        unique_together = [['course', 'term']]

    def __str__(self):
        return f"{self.course.title} - {self.term}"

    @property
    def available_seats(self):
        return self.capacity - self.enrollment_count


class ClassGroup(models.Model):
    """گروه کلاسی (زمان و مکان)"""
    offering = models.ForeignKey(
        CourseOffering,
        on_delete=models.CASCADE,
        related_name='class_groups',
        verbose_name='ارائه درس'
    )
    section_number = models.IntegerField(verbose_name='شماره گروه')
    DAY_CHOICES = (
        ('saturday', 'شنبه'),
        ('sunday', 'یکشنبه'),
        ('monday', 'دوشنبه'),
        ('tuesday', 'سه‌شنبه'),
        ('wednesday', 'چهارشنبه'),
        ('thursday', 'پنجشنبه'),
        ('friday', 'جمعه'),
    )
    day = models.CharField(
        max_length=10,
        choices=DAY_CHOICES,
        verbose_name='روز'
    )
    start_time = models.TimeField(verbose_name='ساعت شروع')
    end_time = models.TimeField(verbose_name='ساعت پایان')
    classroom = models.CharField(max_length=50, verbose_name='کلاس')

    class Meta:
        verbose_name = 'گروه کلاسی'
        verbose_name_plural = 'گروه‌های کلاسی'
        unique_together = [['offering', 'section_number']]

    def __str__(self):
        return f"{self.offering.course.title} - گروه {self.section_number}"


class Enrollment(models.Model):
    """ثبت‌نام دانشجو در کلاس"""
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='enrollments',
        verbose_name='دانشجو'
    )
    class_group = models.ForeignKey(
        ClassGroup,
        on_delete=models.CASCADE,
        related_name='enrollments',
        verbose_name='گروه کلاسی'
    )
    enrollment_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت‌نام'
    )
    STATUS_CHOICES = (
        ('active', 'فعال'),
        ('dropped', 'حذف شده'),
        ('completed', 'گذرانده شده'),
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active',
        verbose_name='وضعیت'
    )
    grade = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        verbose_name='نمره'
    )

    class Meta:
        verbose_name = 'ثبت‌نام'
        verbose_name_plural = 'ثبت‌نام‌ها'
        unique_together = [['student', 'class_group']]

    def __str__(self):
        return f"{self.student} - {self.class_group}"


class Attendance(models.Model):
    """حضور و غیاب"""
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name='attendances',
        verbose_name='ثبت‌نام'
    )
    date = models.DateField(verbose_name='تاریخ')
    ATTENDANCE_CHOICES = (
        ('present', 'حاضر'),
        ('absent', 'غایب'),
        ('late', 'تأخیر'),
    )
    status = models.CharField(
        max_length=10,
        choices=ATTENDANCE_CHOICES,
        default='present',
        verbose_name='وضعیت'
    )

    class Meta:
        verbose_name = 'حضور و غیاب'
        verbose_name_plural = 'حضور و غیاب‌ها'
        unique_together = [['enrollment', 'date']]

    def __str__(self):
        return f"{self.enrollment.student} - {self.date} - {self.get_status_display()}"

