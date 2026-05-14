from django.contrib import admin
from .models import (
    Department, Major, Student, Professor, Course,
    Term, CourseOffering, ClassGroup, Enrollment, Attendance
)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')


@admin.register(Major)
class MajorAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'department')


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'user', 'major', 'entry_year', 'gpa')
    search_fields = ('student_id', 'user__first_name', 'user__last_name')


@admin.register(Professor)
class ProfessorAdmin(admin.ModelAdmin):
    list_display = ('professor_id', 'user', 'department', 'rank')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_code', 'title', 'credits', 'department', 'course_type')
    filter_horizontal = ('corequisites', 'allowed_majors')


@admin.register(Term)
class TermAdmin(admin.ModelAdmin):
    list_display = ('term_code', 'year', 'semester', 'is_active')


@admin.register(CourseOffering)
class CourseOfferingAdmin(admin.ModelAdmin):
    list_display = ('course', 'term', 'professor', 'capacity', 'enrollment_count')


@admin.register(ClassGroup)
class ClassGroupAdmin(admin.ModelAdmin):
    list_display = ('offering', 'section_number', 'day', 'start_time', 'end_time', 'classroom')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'class_group', 'status', 'grade', 'enrollment_date')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'date', 'status')