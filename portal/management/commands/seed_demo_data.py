from datetime import time

from django.core.management.base import BaseCommand

from portal.models import Announcement, Course, Enrollment, LecturerProfile, Material, StudentProfile, TimetableEntry, User, Grade


class Command(BaseCommand):
    help = 'Seed demo data for the university portal.'

    def handle(self, *args, **options):
        admin_user, _ = User.objects.get_or_create(
            email='admin@university.local',
            defaults={'username': 'admin', 'role': User.Roles.ADMINISTRATOR, 'is_staff': True, 'is_superuser': True},
        )
        admin_user.set_password('AdminPass123!')
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.role = User.Roles.ADMINISTRATOR
        admin_user.save()

        lecturer_user, _ = User.objects.get_or_create(
            email='lecturer@university.local',
            defaults={'username': 'lecturer', 'role': User.Roles.LECTURER, 'first_name': 'Abdul', 'last_name': 'Falade'},
        )
        lecturer_user.set_password('LecturerPass123!')
        lecturer_user.save()
        lecturer_profile, _ = LecturerProfile.objects.get_or_create(
            user=lecturer_user,
            defaults={'department': 'Computer Science', 'staff_number': 'LC1001'},
        )

        student_user, _ = User.objects.get_or_create(
            email='student@university.local',
            defaults={'username': 'student', 'role': User.Roles.STUDENT, 'first_name': 'Demo', 'last_name': 'Student'},
        )
        student_user.set_password('StudentPass123!')
        student_user.save()
        student_profile, _ = StudentProfile.objects.get_or_create(
            user=student_user,
            defaults={'program': 'Computer Science', 'matric_number': 'N10XC5'},
        )

        course1, _ = Course.objects.get_or_create(
            code='CSC401',
            defaults={
                'title': 'Web Engineering',
                'credits': 3,
                'capacity': 50,
                'lecturer': lecturer_profile,
                'description': 'University portal systems and web application development.',
            },
        )
        course2, _ = Course.objects.get_or_create(
            code='CSC405',
            defaults={
                'title': 'Database Systems',
                'credits': 3,
                'capacity': 45,
                'lecturer': lecturer_profile,
                'description': 'Relational modeling, normalization, and SQL.',
            },
        )

        Enrollment.objects.get_or_create(student=student_profile, course=course1, semester='First Semester', session='2025/2026')
        enrollment2, _ = Enrollment.objects.get_or_create(student=student_profile, course=course2, semester='First Semester', session='2025/2026')
        Grade.objects.get_or_create(enrollment=enrollment2, defaults={'value': 78})

        TimetableEntry.objects.get_or_create(course=course1, weekday='Monday', start_time=time(9, 0), end_time=time(11, 0), venue='Lab 2')
        TimetableEntry.objects.get_or_create(course=course2, weekday='Wednesday', start_time=time(13, 0), end_time=time(15, 0), venue='Room A12')

        Announcement.objects.get_or_create(
            course=course1,
            title='Welcome to Web Engineering',
            defaults={'message': 'Lecture starts next week. Check your materials page.', 'created_by': lecturer_user},
        )

        self.stdout.write(self.style.SUCCESS('Demo data seeded successfully.'))
