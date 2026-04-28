from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import Course, Enrollment, Grade, LecturerProfile, Material, StudentProfile

User = get_user_model()


class PortalModelTests(TestCase):
    def setUp(self):
        self.student_user = User.objects.create_user(username='student', email='student@test.com', password='Pass1234!', role='student')
        self.student = StudentProfile.objects.create(user=self.student_user, program='Computer Science', matric_number='ST001')
        self.lecturer_user = User.objects.create_user(username='lecturer', email='lecturer@test.com', password='Pass1234!', role='lecturer')
        self.lecturer = LecturerProfile.objects.create(user=self.lecturer_user, department='Computer Science', staff_number='LC001')
        self.course = Course.objects.create(code='CSC401', title='Web Engineering', credits=3, capacity=1, lecturer=self.lecturer)

    def test_enrollment_capacity_validation(self):
        Enrollment.objects.create(student=self.student, course=self.course, semester='First Semester', session='2025/2026')
        second_user = User.objects.create_user(username='student2', email='student2@test.com', password='Pass1234!', role='student')
        second_student = StudentProfile.objects.create(user=second_user, program='CS', matric_number='ST002')
        with self.assertRaises(Exception):
            Enrollment.objects.create(student=second_student, course=self.course, semester='First Semester', session='2025/2026')

    def test_grade_remark_generation(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course, semester='First Semester', session='2025/2026')
        grade = Grade.objects.create(enrollment=enrollment, value=75)
        self.assertEqual(grade.remark, 'A')

    def test_material_file_extension_validation(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course, semester='First Semester', session='2025/2026')
        bad_file = SimpleUploadedFile('bad.exe', b'filecontent', content_type='application/octet-stream')
        material = Material(course=self.course, title='Bad', file=bad_file, uploaded_by=self.lecturer_user)
        with self.assertRaises(Exception):
            material.full_clean()


class PortalViewTests(TestCase):
    def setUp(self):
        self.student_user = User.objects.create_user(username='student', email='student@test.com', password='Pass1234!', role='student')
        self.student = StudentProfile.objects.create(user=self.student_user, program='Computer Science', matric_number='ST001')

    def test_student_dashboard_requires_login(self):
        response = self.client.get(reverse('student_dashboard'))
        self.assertEqual(response.status_code, 302)
