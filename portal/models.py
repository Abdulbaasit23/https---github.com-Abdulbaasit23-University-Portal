from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    class Roles(models.TextChoices):
        STUDENT = 'student', 'Student'
        LECTURER = 'lecturer', 'Lecturer'
        ADMINISTRATOR = 'administrator', 'Administrator'

    role = models.CharField(max_length=20, choices=Roles.choices, default=Roles.STUDENT)
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return f"{self.get_full_name() or self.email} ({self.role})"


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    program = models.CharField(max_length=255)
    matric_number = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.email


class LecturerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='lecturer_profile')
    department = models.CharField(max_length=255)
    staff_number = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.email


class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=255)
    credits = models.PositiveIntegerField(default=3)
    capacity = models.PositiveIntegerField(default=40)
    lecturer = models.ForeignKey(
        LecturerProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='courses',
    )
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.code} - {self.title}"

    @property
    def seats_left(self):
        return max(self.capacity - self.enrollments.count(), 0)


class Enrollment(models.Model):
    class SemesterChoices(models.TextChoices):
        FIRST = 'First Semester', 'First Semester'
        SECOND = 'Second Semester', 'Second Semester'

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    semester = models.CharField(max_length=30, choices=SemesterChoices.choices)
    session = models.CharField(max_length=20, default='2025/2026')
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course', 'semester', 'session')
        ordering = ['-registered_at']

    def clean(self):
        if self.pk is None and self.course.enrollments.count() >= self.course.capacity:
            raise ValidationError('Enrollment Failure: This course is already full.')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student} -> {self.course}"


class Grade(models.Model):
    enrollment = models.OneToOneField(Enrollment, on_delete=models.CASCADE, related_name='grade')
    value = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    remark = models.CharField(max_length=50, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        self.remark = self.compute_remark()
        super().save(*args, **kwargs)

    def compute_remark(self):
        if self.value >= 70:
            return 'A'
        if self.value >= 60:
            return 'B'
        if self.value >= 50:
            return 'C'
        if self.value >= 45:
            return 'D'
        if self.value >= 40:
            return 'E'
        return 'F'

    def __str__(self):
        return f"{self.enrollment} - {self.value}"


class Material(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='materials')
    title = models.CharField(max_length=255)
    file = models.FileField(
        upload_to='materials/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'docx'])],
    )
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_materials')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.title


class Announcement(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='announcements')
    title = models.CharField(max_length=255)
    message = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='announcements')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class TimetableEntry(models.Model):
    class WeekdayChoices(models.TextChoices):
        MONDAY = 'Monday', 'Monday'
        TUESDAY = 'Tuesday', 'Tuesday'
        WEDNESDAY = 'Wednesday', 'Wednesday'
        THURSDAY = 'Thursday', 'Thursday'
        FRIDAY = 'Friday', 'Friday'

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='timetable_entries')
    weekday = models.CharField(max_length=20, choices=WeekdayChoices.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    venue = models.CharField(max_length=255)

    class Meta:
        ordering = ['weekday', 'start_time']

    def __str__(self):
        return f"{self.course.code} - {self.weekday}"
