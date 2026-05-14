import os
import django
from datetime import datetime, timedelta, date, time
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'university_system.settings')
django.setup()
from accounts.models import User
from core.models import (
    Department, Major, Student, Professor, Course,
    Term, CourseOffering, ClassGroup, Enrollment, Attendance
)
from django.utils import timezone
import pytz

# تنظیم timezone برای ایران
TEHRAN_TZ = pytz.timezone('Asia/Tehran')

print("🚀 شروع ایجاد داده‌های آزمایشی...\n")

# ============================================
# ۱. ایجاد گروه‌های آموزشی
# ============================================
print("📚 ایجاد گروه‌های آموزشی...")

departments = {
    'comp': Department.objects.get_or_create(name='مهندسی کامپیوتر', code='COMP')[0],
    'elec': Department.objects.get_or_create(name='مهندسی برق', code='ELEC')[0],
    'mech': Department.objects.get_or_create(name='مهندسی مکانیک', code='MECH')[0],
    'math': Department.objects.get_or_create(name='ریاضی و آمار', code='MATH')[0],
    'phys': Department.objects.get_or_create(name='فیزیک', code='PHYS')[0],
    'gen': Department.objects.get_or_create(name='دروس عمومی', code='GEN')[0],
    'ind': Department.objects.get_or_create(name='مهندسی صنایع', code='IND')[0],
}

print(f"   ✅ {len(departments)} گروه آموزشی ایجاد شد.\n")

# ============================================
# ۲. ایجاد رشته‌های تحصیلی
# ============================================
print("🎓 ایجاد رشته‌های تحصیلی...")

majors_data = [
    ('نرم‌افزار', 'SE', departments['comp']),
    ('سخت‌افزار', 'HW', departments['comp']),
    ('هوش مصنوعی', 'AI', departments['comp']),
    ('شبکه‌های کامپیوتری', 'NET', departments['comp']),
    ('الکترونیک', 'EL', departments['elec']),
    ('قدرت', 'POW', departments['elec']),
    ('مخابرات', 'COM', departments['elec']),
    ('طراحی جامدات', 'SOL', departments['mech']),
    ('سیالات', 'FLU', departments['mech']),
    ('ریاضی کاربردی', 'AMA', departments['math']),
    ('آمار', 'STAT', departments['math']),
    ('فیزیک هسته‌ای', 'NUC', departments['phys']),
    ('فیزیک حالت جامد', 'SOLP', departments['phys']),
    ('صنایع', 'IE', departments['ind']),
]

majors = {}
for name, code, dept in majors_data:
    majors[code] = Major.objects.get_or_create(name=name, code=code, department=dept)[0]

print(f"   ✅ {len(majors)} رشته تحصیلی ایجاد شد.\n")

# ============================================
# ۳. ایجاد ترم‌های تحصیلی
# ============================================
print("📅 ایجاد ترم‌های تحصیلی...")

terms_data = [
    {
        'year': 1401, 'semester': '1',
        'reg_start': datetime(1401, 6, 15, 8, 0),
        'reg_end': datetime(1401, 6, 25, 23, 59),
        'add_drop_start': datetime(1401, 7, 1, 8, 0),
        'add_drop_end': datetime(1401, 7, 7, 23, 59),
        'term_start': date(1401, 7, 1),
        'term_end': date(1401, 10, 30),
    },
    {
        'year': 1401, 'semester': '2',
        'reg_start': datetime(1401, 11, 15, 8, 0),
        'reg_end': datetime(1401, 11, 25, 23, 59),
        'add_drop_start': datetime(1401, 12, 1, 8, 0),
        'add_drop_end': datetime(1401, 12, 7, 23, 59),
        'term_start': date(1401, 12, 1),
        'term_end': date(1402, 3, 30),
    },
    {
        'year': 1402, 'semester': '1',
        'reg_start': datetime(1402, 6, 15, 8, 0),
        'reg_end': datetime(1402, 6, 25, 23, 59),
        'add_drop_start': datetime(1402, 7, 1, 8, 0),
        'add_drop_end': datetime(1402, 7, 7, 23, 59),
        'term_start': date(1402, 7, 1),
        'term_end': date(1402, 10, 30),
    },
    {
        'year': 1402, 'semester': '2',
        'reg_start': datetime(1402, 11, 15, 8, 0),
        'reg_end': datetime(1402, 11, 25, 23, 59),
        'add_drop_start': datetime(1402, 12, 1, 8, 0),
        'add_drop_end': datetime(1402, 12, 7, 23, 59),
        'term_start': date(1402, 12, 1),
        'term_end': date(1403, 3, 30),
    },
    {
        'year': 1403, 'semester': '1',
        'reg_start': datetime(1403, 6, 15, 8, 0),
        'reg_end': datetime(1403, 6, 25, 23, 59),
        'add_drop_start': datetime(1403, 7, 1, 8, 0),
        'add_drop_end': datetime(1403, 7, 7, 23, 59),
        'term_start': date(1403, 7, 1),
        'term_end': date(1403, 10, 30),
        'is_active': True,
    },
]

terms = {}
for data in terms_data:
    term = Term.objects.create(
        year=data['year'],
        semester=data['semester'],
        registration_start=data['reg_start'],
        registration_end=data['reg_end'],
        add_drop_start=data['add_drop_start'],
        add_drop_end=data['add_drop_end'],
        term_start=data['term_start'],
        term_end=data['term_end'],
        is_active=data.get('is_active', False),
    )
    terms[f"{data['year']}-{data['semester']}"] = term

active_term = terms['1403-1']
print(f"   ✅ {len(terms)} ترم ایجاد شد. ترم فعال: {active_term}\n")

# ============================================
# ۴. ایجاد کاربران و اساتید
# ============================================
print("👨‍🏫 ایجاد اساتید...")

professors_data = [
    {'first_name': 'محمد', 'last_name': 'احمدی', 'national_id': '0010000001', 'prof_id': 'P1001',
     'dept': departments['comp'], 'rank': 'full_prof'},
    {'first_name': 'علی', 'last_name': 'رضایی', 'national_id': '0010000002', 'prof_id': 'P1002',
     'dept': departments['comp'], 'rank': 'associate_prof'},
    {'first_name': 'فاطمه', 'last_name': 'محمدی', 'national_id': '0010000003', 'prof_id': 'P1003',
     'dept': departments['comp'], 'rank': 'assistant_prof'},
    {'first_name': 'حسین', 'last_name': 'کریمی', 'national_id': '0010000004', 'prof_id': 'P1004',
     'dept': departments['elec'], 'rank': 'full_prof'},
    {'first_name': 'زهرا', 'last_name': 'حسینی', 'national_id': '0010000005', 'prof_id': 'P1005',
     'dept': departments['elec'], 'rank': 'associate_prof'},
    {'first_name': 'مریم', 'last_name': 'موسوی', 'national_id': '0010000006', 'prof_id': 'P1006',
     'dept': departments['mech'], 'rank': 'professor'},
    {'first_name': 'رضا', 'last_name': 'جعفری', 'national_id': '0010000007', 'prof_id': 'P1007',
     'dept': departments['math'], 'rank': 'associate_prof'},
    {'first_name': 'سارا', 'last_name': 'نوروزی', 'national_id': '0010000008', 'prof_id': 'P1008',
     'dept': departments['math'], 'rank': 'assistant_prof'},
    {'first_name': 'امیر', 'last_name': 'صادقی', 'national_id': '0010000009', 'prof_id': 'P1009',
     'dept': departments['phys'], 'rank': 'full_prof'},
    {'first_name': 'الناز', 'last_name': 'قاسمی', 'national_id': '0010000010', 'prof_id': 'P1010',
     'dept': departments['gen'], 'rank': 'associate_prof'},
    {'first_name': 'بهروز', 'last_name': 'ملکی', 'national_id': '0010000011', 'prof_id': 'P1011',
     'dept': departments['gen'], 'rank': 'assistant_prof'},
    {'first_name': 'ندا', 'last_name': 'اکبری', 'national_id': '0010000012', 'prof_id': 'P1012',
     'dept': departments['ind'], 'rank': 'associate_prof'},
]

professors = {}
for data in professors_data:
    user = User.objects.create_user(
        username=data['national_id'],
        password='prof123',
        first_name=data['first_name'],
        last_name=data['last_name'],
        national_id=data['national_id'],
        user_type='professor',
    )
    prof = Professor.objects.create(
        user=user,
        professor_id=data['prof_id'],
        department=data['dept'],
        rank=data['rank'],
    )
    professors[data['prof_id']] = prof

print(f"   ✅ {len(professors)} استاد ایجاد شد. (رمز همه: prof123)\n")

# ============================================
# ۵. ایجاد دروس
# ============================================
print("📖 ایجاد دروس...")

# اول دروس پایه رو ایجاد می‌کنیم (بدون پیش‌نیاز)
base_courses_data = [
    ('MATH101', 'ریاضی عمومی ۱', 3, departments['math'], 'required'),
    ('MATH102', 'ریاضی عمومی ۲', 3, departments['math'], 'required'),
    ('PHYS101', 'فیزیک پایه ۱', 3, departments['phys'], 'required'),
    ('PHYS102', 'فیزیک پایه ۲', 3, departments['phys'], 'required'),
    ('GEN101', 'زبان انگلیسی عمومی', 3, departments['gen'], 'general'),
    ('GEN102', 'فارسی', 3, departments['gen'], 'general'),
    ('GEN103', 'اندیشه اسلامی ۱', 2, departments['gen'], 'general'),
    ('GEN104', 'تاریخ اسلام', 2, departments['gen'], 'general'),
    ('COMP101', 'مبانی کامپیوتر', 3, departments['comp'], 'required'),
]

courses = {}
for code, title, credits, dept, ctype in base_courses_data:
    courses[code] = Course.objects.create(
        course_code=code,
        title=title,
        credits=credits,
        department=dept,
        course_type=ctype,
    )

# دروس تخصصی با پیش‌نیاز
specialized_courses = [
    ('COMP201', 'برنامه‌نویسی پیشرفته', 3, departments['comp'], 'required', 'COMP101'),
    ('COMP202', 'ساختمان داده‌ها', 3, departments['comp'], 'required', 'COMP201'),
    ('COMP203', 'مدار منطقی', 3, departments['comp'], 'required', None),
    ('COMP204', 'معماری کامپیوتر', 3, departments['comp'], 'required', 'COMP203'),
    ('COMP301', 'پایگاه داده', 3, departments['comp'], 'required', 'COMP202'),
    ('COMP302', 'سیستم عامل', 4, departments['comp'], 'required', 'COMP204'),
    ('COMP303', 'شبکه‌های کامپیوتری', 3, departments['comp'], 'required', 'COMP101'),
    ('COMP304', 'هوش مصنوعی', 3, departments['comp'], 'elective', 'COMP202'),
    ('COMP305', 'یادگیری ماشین', 3, departments['comp'], 'elective', 'COMP304'),
    ('COMP401', 'مهندسی نرم‌افزار', 3, departments['comp'], 'required', 'COMP301'),
    ('ELEC201', 'مدارهای الکتریکی', 3, departments['elec'], 'required', 'PHYS102'),
    ('ELEC202', 'الکترونیک ۱', 3, departments['elec'], 'required', 'ELEC201'),
    ('ELEC301', 'سیگنال‌ها و سیستم‌ها', 3, departments['elec'], 'required', 'MATH102'),
    ('ELEC302', 'مخابرات ۱', 3, departments['elec'], 'required', 'ELEC301'),
    ('MECH201', 'استاتیک', 3, departments['mech'], 'required', 'PHYS101'),
    ('MECH202', 'دینامیک', 3, departments['mech'], 'required', 'MECH201'),
    ('MATH201', 'معادلات دیفرانسیل', 3, departments['math'], 'required', 'MATH102'),
    ('MATH202', 'آمار و احتمال', 3, departments['math'], 'required', 'MATH101'),
    ('MATH301', 'تحقیق در عملیات', 3, departments['math'], 'elective', 'MATH102'),
    ('IND201', 'اقتصاد مهندسی', 3, departments['ind'], 'required', 'MATH101'),
]

for code, title, credits, dept, ctype, prereq_code in specialized_courses:
    prereq = courses.get(prereq_code) if prereq_code else None
    courses[code] = Course.objects.create(
        course_code=code,
        title=title,
        credits=credits,
        department=dept,
        course_type=ctype,
        prerequisite=prereq,
    )

# تنظیم هم‌نیازها
courses['COMP202'].corequisites.add(courses['MATH201'])
courses['MATH201'].corequisites.add(courses['COMP202'])

courses['COMP204'].corequisites.add(courses['ELEC201'])

# تنظیم رشته‌های مجاز برای دروس تخصصی
comp_majors = [majors['SE'], majors['HW'], majors['AI'], majors['NET']]
elec_majors = [majors['EL'], majors['POW'], majors['COM']]
mech_majors = [majors['SOL'], majors['FLU']]

for code in ['COMP201', 'COMP202', 'COMP203', 'COMP204', 'COMP301', 'COMP302', 'COMP303', 'COMP304', 'COMP305',
             'COMP401']:
    courses[code].allowed_majors.set(comp_majors)

for code in ['ELEC201', 'ELEC202', 'ELEC301', 'ELEC302']:
    courses[code].allowed_majors.set(elec_majors)

for code in ['MECH201', 'MECH202']:
    courses[code].allowed_majors.set(mech_majors)

print(f"   ✅ {len(courses)} درس ایجاد شد.\n")

# ============================================
# ۶. ایجاد دانشجویان
# ============================================
print("👨‍🎓 ایجاد دانشجویان...")

students_data = [
    # کامپیوتر - نرم‌افزار
    {'first_name': 'آرش', 'last_name': 'بهرامی', 'national_id': '0020000001', 'student_id': '98001',
     'major': majors['SE'], 'year': 1398, 'birth': date(1380, 3, 15)},
    {'first_name': 'سارا', 'last_name': 'امینی', 'national_id': '0020000002', 'student_id': '98002',
     'major': majors['SE'], 'year': 1398, 'birth': date(1380, 7, 22)},
    {'first_name': 'امیر', 'last_name': 'فتحی', 'national_id': '0020000003', 'student_id': '99001',
     'major': majors['SE'], 'year': 1399, 'birth': date(1381, 1, 10)},
    {'first_name': 'نگار', 'last_name': 'صالحی', 'national_id': '0020000004', 'student_id': '99002',
     'major': majors['SE'], 'year': 1399, 'birth': date(1381, 5, 8)},
    {'first_name': 'کیان', 'last_name': 'مرادی', 'national_id': '0020000005', 'student_id': '00001',
     'major': majors['SE'], 'year': 1400, 'birth': date(1382, 9, 1)},
    {'first_name': 'درسا', 'last_name': 'زارع', 'national_id': '0020000006', 'student_id': '00002',
     'major': majors['SE'], 'year': 1400, 'birth': date(1382, 11, 17)},
    {'first_name': 'پویا', 'last_name': 'ناصری', 'national_id': '0020000007', 'student_id': '01001',
     'major': majors['SE'], 'year': 1401, 'birth': date(1383, 2, 25)},
    {'first_name': 'هستی', 'last_name': 'فلاحی', 'national_id': '0020000008', 'student_id': '01002',
     'major': majors['SE'], 'year': 1401, 'birth': date(1383, 6, 12)},
    {'first_name': 'رهام', 'last_name': 'طاهری', 'national_id': '0020000009', 'student_id': '02001',
     'major': majors['SE'], 'year': 1402, 'birth': date(1384, 4, 30)},
    {'first_name': 'آوین', 'last_name': 'رحیمی', 'national_id': '0020000010', 'student_id': '02002',
     'major': majors['SE'], 'year': 1402, 'birth': date(1384, 8, 5)},

    # کامپیوتر - هوش مصنوعی
    {'first_name': 'پارسا', 'last_name': 'نیک‌نام', 'national_id': '0020000011', 'student_id': '98003',
     'major': majors['AI'], 'year': 1398, 'birth': date(1380, 2, 18)},
    {'first_name': 'مهسا', 'last_name': 'کاظمی', 'national_id': '0020000012', 'student_id': '99003',
     'major': majors['AI'], 'year': 1399, 'birth': date(1381, 8, 3)},
    {'first_name': 'سینا', 'last_name': 'یزدانی', 'national_id': '0020000013', 'student_id': '00003',
     'major': majors['AI'], 'year': 1400, 'birth': date(1382, 12, 20)},

    # کامپیوتر - سخت‌افزار
    {'first_name': 'رادین', 'last_name': 'میرزایی', 'national_id': '0020000014', 'student_id': '98004',
     'major': majors['HW'], 'year': 1398, 'birth': date(1380, 5, 7)},
    {'first_name': 'ترانه', 'last_name': 'صفوی', 'national_id': '0020000015', 'student_id': '99004',
     'major': majors['HW'], 'year': 1399, 'birth': date(1381, 9, 14)},

    # برق - الکترونیک
    {'first_name': 'ماهان', 'last_name': 'فرهادی', 'national_id': '0020000016', 'student_id': '98005',
     'major': majors['EL'], 'year': 1398, 'birth': date(1380, 4, 11)},
    {'first_name': 'نیلوفر', 'last_name': 'شریفی', 'national_id': '0020000017', 'student_id': '99005',
     'major': majors['EL'], 'year': 1399, 'birth': date(1381, 6, 28)},
    {'first_name': 'بردیا', 'last_name': 'پورمحمد', 'national_id': '0020000018', 'student_id': '00004',
     'major': majors['EL'], 'year': 1400, 'birth': date(1382, 3, 5)},

    # برق - مخابرات
    {'first_name': 'شیدا', 'last_name': 'رستمی', 'national_id': '0020000019', 'student_id': '99006',
     'major': majors['COM'], 'year': 1399, 'birth': date(1381, 11, 9)},

    # مکانیک
    {'first_name': 'کاوه', 'last_name': 'عسگری', 'national_id': '0020000020', 'student_id': '98006',
     'major': majors['SOL'], 'year': 1398, 'birth': date(1380, 1, 20)},
    {'first_name': 'غزل', 'last_name': 'هاشمی', 'national_id': '0020000021', 'student_id': '99007',
     'major': majors['FLU'], 'year': 1399, 'birth': date(1381, 4, 15)},

    # دانشجویان جدید (۱۴۰۲)
    {'first_name': 'آرتین', 'last_name': 'شیرازی', 'national_id': '0020000022', 'student_id': '02003',
     'major': majors['SE'], 'year': 1402, 'birth': date(1384, 1, 8)},
    {'first_name': 'نیکا', 'last_name': 'اسدی', 'national_id': '0020000023', 'student_id': '02004',
     'major': majors['AI'], 'year': 1402, 'birth': date(1384, 3, 22)},
    {'first_name': 'سپهر', 'last_name': 'گلزار', 'national_id': '0020000024', 'student_id': '02005',
     'major': majors['EL'], 'year': 1402, 'birth': date(1384, 7, 14)},
    {'first_name': 'باران', 'last_name': 'دلاور', 'national_id': '0020000025', 'student_id': '02006',
     'major': majors['SOL'], 'year': 1402, 'birth': date(1384, 10, 30)},
]

students = {}
for data in students_data:
    user = User.objects.create_user(
        username=data['national_id'],
        password='student123',
        first_name=data['first_name'],
        last_name=data['last_name'],
        national_id=data['national_id'],
        user_type='student',
    )
    student = Student.objects.create(
        user=user,
        student_id=data['student_id'],
        major=data['major'],
        entry_year=data['year'],
        birth_date=data['birth'],
    )
    students[data['student_id']] = student

print(f"   ✅ {len(students)} دانشجو ایجاد شد. (رمز همه: student123)\n")

# ============================================
# ۷. ایجاد ارائه‌های درس برای ترم فعال
# ============================================
print("🏫 ایجاد ارائه‌های درس برای ترم فعال...")

offerings_data = [
    ('MATH101', professors['P1007'], 40),
    ('MATH102', professors['P1008'], 35),
    ('MATH201', professors['P1007'], 30),
    ('MATH202', professors['P1008'], 35),
    ('PHYS101', professors['P1009'], 40),
    ('PHYS102', professors['P1009'], 35),
    ('GEN101', professors['P1010'], 50),
    ('GEN102', professors['P1011'], 50),
    ('GEN103', professors['P1010'], 50),
    ('GEN104', professors['P1011'], 50),
    ('COMP101', professors['P1003'], 40),
    ('COMP201', professors['P1001'], 35),
    ('COMP202', professors['P1002'], 30),
    ('COMP203', professors['P1003'], 35),
    ('COMP204', professors['P1001'], 30),
    ('COMP301', professors['P1002'], 25),
    ('COMP302', professors['P1001'], 25),
    ('COMP303', professors['P1002'], 30),
    ('COMP304', professors['P1003'], 25),
    ('COMP401', professors['P1001'], 20),
    ('ELEC201', professors['P1004'], 35),
    ('ELEC202', professors['P1005'], 30),
    ('ELEC301', professors['P1004'], 25),
    ('MECH201', professors['P1006'], 35),
    ('MECH202', professors['P1006'], 30),
    ('MATH301', professors['P1008'], 30),
    ('IND201', professors['P1012'], 35),
]

offerings = []
for course_code, prof, capacity in offerings_data:
    offering = CourseOffering.objects.get_or_create(
        course=courses[course_code],
        term=active_term,
        defaults={'professor': prof, 'capacity': capacity}
    )[0]
    offerings.append(offering)

print(f"   ✅ {len(offerings)} ارائه درس ایجاد شد.\n")

# ============================================
# ۸. ایجاد گروه‌های کلاسی
# ============================================
print("🕐 ایجاد گروه‌های کلاسی...")

class_groups_data = {
    'MATH101': [
        {'section': 1, 'day': 'saturday', 'start': '08:00', 'end': '10:00', 'room': '101'},
        {'section': 2, 'day': 'monday', 'start': '10:00', 'end': '12:00', 'room': '102'},
    ],
    'MATH102': [
        {'section': 1, 'day': 'sunday', 'start': '08:00', 'end': '10:00', 'room': '103'},
        {'section': 2, 'day': 'tuesday', 'start': '14:00', 'end': '16:00', 'room': '104'},
    ],
    'MATH201': [
        {'section': 1, 'day': 'monday', 'start': '08:00', 'end': '10:00', 'room': '105'},
    ],
    'MATH202': [
        {'section': 1, 'day': 'wednesday', 'start': '10:00', 'end': '12:00', 'room': '106'},
    ],
    'PHYS101': [
        {'section': 1, 'day': 'saturday', 'start': '10:00', 'end': '12:00', 'room': '201'},
        {'section': 2, 'day': 'sunday', 'start': '14:00', 'end': '16:00', 'room': '202'},
    ],
    'PHYS102': [
        {'section': 1, 'day': 'monday', 'start': '10:00', 'end': '12:00', 'room': '203'},
    ],
    'GEN101': [
        {'section': 1, 'day': 'tuesday', 'start': '08:00', 'end': '10:00', 'room': '301'},
    ],
    'GEN102': [
        {'section': 1, 'day': 'wednesday', 'start': '08:00', 'end': '10:00', 'room': '302'},
    ],
    'GEN103': [
        {'section': 1, 'day': 'saturday', 'start': '14:00', 'end': '16:00', 'room': '303'},
    ],
    'GEN104': [
        {'section': 1, 'day': 'sunday', 'start': '10:00', 'end': '12:00', 'room': '304'},
    ],
    'COMP101': [
        {'section': 1, 'day': 'saturday', 'start': '10:00', 'end': '12:00', 'room': '401'},
        {'section': 2, 'day': 'monday', 'start': '14:00', 'end': '16:00', 'room': '402'},
    ],
    'COMP201': [
        {'section': 1, 'day': 'sunday', 'start': '08:00', 'end': '10:00', 'room': '403'},
    ],
    'COMP202': [
        {'section': 1, 'day': 'tuesday', 'start': '10:00', 'end': '12:00', 'room': '404'},
    ],
    'COMP203': [
        {'section': 1, 'day': 'monday', 'start': '08:00', 'end': '10:00', 'room': '405'},
    ],
    'COMP204': [
        {'section': 1, 'day': 'wednesday', 'start': '10:00', 'end': '12:00', 'room': '406'},
    ],
    'COMP301': [
        {'section': 1, 'day': 'saturday', 'start': '14:00', 'end': '16:00', 'room': '407'},
    ],
    'COMP302': [
        {'section': 1, 'day': 'sunday', 'start': '14:00', 'end': '16:00', 'room': '408'},
    ],
    'COMP303': [
        {'section': 1, 'day': 'tuesday', 'start': '14:00', 'end': '16:00', 'room': '409'},
    ],
    'COMP304': [
        {'section': 1, 'day': 'monday', 'start': '14:00', 'end': '16:00', 'room': '410'},
    ],
    'COMP401': [
        {'section': 1, 'day': 'wednesday', 'start': '08:00', 'end': '10:00', 'room': '411'},
    ],
    'ELEC201': [
        {'section': 1, 'day': 'saturday', 'start': '08:00', 'end': '10:00', 'room': '501'},
    ],
    'ELEC202': [
        {'section': 1, 'day': 'sunday', 'start': '10:00', 'end': '12:00', 'room': '502'},
    ],
    'ELEC301': [
        {'section': 1, 'day': 'tuesday', 'start': '08:00', 'end': '10:00', 'room': '503'},
    ],
    'MECH201': [
        {'section': 1, 'day': 'monday', 'start': '10:00', 'end': '12:00', 'room': '601'},
    ],
    'MECH202': [
        {'section': 1, 'day': 'wednesday', 'start': '14:00', 'end': '16:00', 'room': '602'},
    ],
    'MATH301': [
        {'section': 1, 'day': 'thursday', 'start': '08:00', 'end': '10:00', 'room': '107'},
    ],
    'IND201': [
        {'section': 1, 'day': 'thursday', 'start': '10:00', 'end': '12:00', 'room': '701'},
    ],
}

class_groups = {}
for offering in offerings:
    code = offering.course.course_code
    if code in class_groups_data:
        for data in class_groups_data[code]:
            cg = ClassGroup.objects.create(
                offering=offering,
                section_number=data['section'],
                day=data['day'],
                start_time=time.fromisoformat(data['start']),
                end_time=time.fromisoformat(data['end']),
                classroom=data['room'],
            )
            key = f"{code}_G{data['section']}"
            class_groups[key] = cg

print(f"   ✅ گروه‌های کلاسی ایجاد شد.\n")

# ============================================
# ۹. ایجاد ثبت‌نام‌ها (ترم‌های گذشته + ترم جاری)
# ============================================
print("📝 ایجاد ثبت‌نام‌ها...")

# ترم‌های گذشته برای شبیه‌سازی
past_terms_offerings = {
    '1401-1': ['MATH101', 'PHYS101', 'GEN101', 'GEN102', 'COMP101'],
    '1401-2': ['MATH102', 'PHYS102', 'GEN103', 'GEN104', 'COMP201'],
    '1402-1': ['MATH201', 'MATH202', 'COMP202', 'COMP203', 'ELEC201'],
    '1402-2': ['COMP204', 'COMP301', 'COMP303', 'ELEC202', 'MECH201'],
}

# ثبت‌نام برای دانشجویان قدیمی در ترم‌های گذشته
past_grades = {
    '98001': {'MATH101': 18, 'PHYS101': 16, 'GEN101': 19, 'GEN102': 17, 'COMP101': 20,
              'MATH102': 15, 'PHYS102': 14, 'GEN103': 18, 'GEN104': 19, 'COMP201': 17,
              'MATH201': 16, 'MATH202': 15, 'COMP202': 18, 'COMP203': 17, 'ELEC201': 14,
              'COMP204': 19, 'COMP301': 20, 'COMP303': 18, 'ELEC202': 15, 'MECH201': 13},
    '98002': {'MATH101': 19, 'PHYS101': 18, 'GEN101': 20, 'GEN102': 16, 'COMP101': 19,
              'MATH102': 17, 'PHYS102': 15, 'GEN103': 19, 'GEN104': 18, 'COMP201': 20,
              'MATH201': 18, 'MATH202': 14, 'COMP202': 19, 'COMP203': 18, 'ELEC201': 16,
              'COMP204': 20, 'COMP301': 19, 'COMP303': 17, 'ELEC202': 14, 'MECH201': 15},
    '99001': {'MATH101': 14, 'PHYS101': 12, 'GEN101': 15, 'GEN102': 18, 'COMP101': 16,
              'MATH102': 11, 'PHYS102': 13, 'GEN103': 17, 'GEN104': 16, 'COMP201': 14,
              'MATH201': 15, 'MATH202': 12, 'COMP202': 16, 'COMP203': 14},
    '99002': {'MATH101': 17, 'PHYS101': 19, 'GEN101': 18, 'GEN102': 15, 'COMP101': 17,
              'MATH102': 16, 'PHYS102': 18, 'GEN103': 20, 'GEN104': 19, 'COMP201': 16,
              'MATH201': 17, 'MATH202': 18, 'COMP202': 15, 'COMP203': 19},
}

# ایجاد ارائه‌های گذشته (ساده‌شده)
past_offerings = {}
for term_code, course_codes in past_terms_offerings.items():
    term = terms[term_code]
    for code in course_codes:
        # یک استاد رندوم برای هر درس
        prof = professors.get(f'P{1000 + (hash(code) % 12 + 1):04d}', professors['P1007'])
        offering = CourseOffering.objects.get_or_create(
            course=courses[code],
            term=term,
            defaults={'professor': prof, 'capacity': 30}
        )[0]
        past_offerings[f"{term_code}_{code}"] = offering

        # گروه کلاسی
        cg = ClassGroup.objects.get_or_create(
            offering=offering,
            section_number=1,
            defaults={
                'day': 'saturday',
                'start_time': time(8, 0),
                'end_time': time(10, 0),
                'classroom': '101'
            }
        )[0]

# ثبت‌نام‌های گذشته
for student_id, grades in past_grades.items():
    student = students[student_id]
    for course_code, grade in grades.items():
        # پیدا کردن ترم و ارائه
        for term_code, course_codes in past_terms_offerings.items():
            if course_code in course_codes:
                key = f"{term_code}_{course_code}"
                if key in past_offerings:
                    offering = past_offerings[key]
                    cg = ClassGroup.objects.filter(offering=offering).first()
                    if cg:
                        Enrollment.objects.create(
                            student=student,
                            class_group=cg,
                            status='completed',
                            grade=grade,
                        )
                        offering.enrollment_count += 1
                        offering.save()
                break

# محاسبه معدل دانشجویان قدیمی
for student_id, grades in past_grades.items():
    student = students[student_id]
    avg = sum(grades.values()) / len(grades)
    student.gpa = round(avg, 2)
    student.save()

print(f"   ✅ ثبت‌نام‌های گذشته ایجاد شد.\n")

# ============================================
# ۱۰. ثبت‌نام ترم جاری
# ============================================
print("📝 ایجاد ثبت‌نام‌های ترم جاری...")

current_enrollments = {
    # دانشجویان سال آخر (۹۸)
    '98001': ['COMP401', 'COMP304', 'MATH301', 'GEN102'],
    '98002': ['COMP401', 'COMP304', 'IND201', 'GEN102'],

    # دانشجویان سال سوم (۹۹)
    '99001': ['COMP302', 'COMP301', 'COMP303', 'GEN103', 'MATH301'],
    '99002': ['COMP302', 'COMP301', 'COMP303', 'GEN103', 'MATH202'],

    # دانشجویان سال دوم (۰۰)
    '00001': ['COMP202', 'COMP203', 'MATH201', 'PHYS102', 'GEN103'],
    '00002': ['COMP202', 'COMP203', 'MATH201', 'PHYS102', 'GEN104'],
    '00003': ['COMP202', 'COMP203', 'MATH201', 'PHYS102', 'GEN103'],

    # دانشجویان سال اول (۰۱)
    '01001': ['MATH101', 'PHYS101', 'GEN101', 'COMP101'],
    '01002': ['MATH101', 'PHYS101', 'GEN101', 'COMP101'],

    # برق
    '98005': ['ELEC301', 'ELEC202', 'MATH301'],
    '99005': ['ELEC202', 'ELEC201', 'PHYS102', 'MATH202'],
    '00004': ['ELEC201', 'PHYS102', 'MATH202', 'GEN104'],

    # مکانیک
    '98006': ['MECH202', 'MATH301', 'GEN102'],
    '99007': ['MECH201', 'PHYS102', 'MATH202', 'GEN103'],
}

for student_id, course_codes in current_enrollments.items():
    student = students.get(student_id)
    if not student:
        continue

    for code in course_codes:
        offering = CourseOffering.objects.filter(
            course=courses[code],
            term=active_term
        ).first()

        if not offering:
            continue

        # انتخاب گروه کلاسی
        cg = ClassGroup.objects.filter(offering=offering).first()
        if not cg:
            continue

        # ایجاد ثبت‌نام
        Enrollment.objects.create(
            student=student,
            class_group=cg,
            status='active',
        )

        # به‌روزرسانی ظرفیت
        offering.enrollment_count += 1
        offering.save()

# دانشجویان جدید (۰۲) - فقط ثبت‌نام نکردن (می‌خوان تست کنن)
print(f"   ✅ ثبت‌نام‌های ترم جاری ایجاد شد.\n")

# ============================================
# ۱۱. ایجاد حضور و غیاب نمونه
# ============================================
print("✅ ایجاد حضور و غیاب نمونه...")

# چند جلسه برای یکی از کلاس‌ها
sample_enrollments = Enrollment.objects.filter(
    class_group__offering__term=active_term,
    status='active'
)[:10]

for enrollment in sample_enrollments:
    for i in range(5):
        session_date = date(1403, 7, 1) + timedelta(weeks=i)
        Attendance.objects.get_or_create(
            enrollment=enrollment,
            date=session_date,
            defaults={'status': 'present' if i % 3 != 0 else 'absent'}
        )

print(f"   ✅ حضور و غیاب ایجاد شد.\n")

# ============================================
# پایان
# ============================================
print("=" * 60)
print("🎉 داده‌های آزمایشی با موفقیت ایجاد شد!")
print("=" * 60)
print(f"""
📊 خلاصه:
   ├── گروه‌های آموزشی: {len(departments)}
   ├── رشته‌ها: {len(majors)}
   ├── ترم‌ها: {len(terms)}
   ├── اساتید: {len(professors)}
   ├── دانشجویان: {len(students)}
   ├── دروس: {len(courses)}
   ├── ارائه‌ها (ترم جاری): {len(offerings)}
   └── ثبت‌نام‌های فعال: {Enrollment.objects.filter(status='active').count()}

🔑 اطلاعات ورود:
   ├── مدیر: admin / admin
   ├── اساتید: کد ملی / prof123
   └── دانشجویان: کد ملی / student123

📋 دانشجویان نمونه برای تست:
   ├── ۹۸۰۰۱ (آرش بهرامی) - سال آخر نرم‌افزار - معدل {students['98001'].gpa}
   ├── ۹۹۰۰۱ (امیر فتحی) - سال سوم نرم‌افزار - معدل {students['99001'].gpa}
   ├── ۰۰۰۰۱ (کیان مرادی) - سال دوم نرم‌افزار - معدل {students['00001'].gpa}
   ├── ۰۱۰۰۱ (پویا ناصری) - سال اول نرم‌افزار - معدل {students['01001'].gpa}
   └── ۰۲۰۰۳ (آرتین شیرازی) - جدید - هنوز ثبت‌نام نکرده

🌐 آدرس: http://127.0.0.1:8000
""")
