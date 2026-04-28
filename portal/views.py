from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Count
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .decorators import role_required
from .forms import AnnouncementForm, CourseRegistrationForm, GradeForm, MaterialForm
from .models import Announcement, Course, Enrollment, Grade, Material, StudentProfile, TimetableEntry

User = get_user_model()


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')
    return render(request, 'home.html')


@login_required
def dashboard_redirect(request):
    if request.user.is_superuser or request.user.role == User.Roles.ADMINISTRATOR:
        return redirect('admin_dashboard')
    if request.user.role == User.Roles.LECTURER:
        return redirect('lecturer_dashboard')
    if request.user.role == User.Roles.STUDENT:
        return redirect('student_dashboard')

    messages.error(request, 'No role has been assigned to your account yet.')
    return redirect('login')


@role_required(User.Roles.STUDENT)
def student_dashboard(request):
    student = getattr(request.user, 'student_profile', None)

    if student is None:
        messages.error(request, 'Your student profile has not been created yet.')
        return redirect('login')

    enrollments = student.enrollments.select_related('course')[:5]
    announcements = Announcement.objects.filter(
        course__enrollments__student=student
    ).distinct()[:5]

    context = {
        'student': student,
        'enrollments': enrollments,
        'announcements': announcements,
        'total_courses': student.enrollments.count(),
        'materials_count': Material.objects.filter(
            course__enrollments__student=student
        ).distinct().count(),
    }
    return render(request, 'student/dashboard.html', context)


@role_required(User.Roles.STUDENT)
def register_course(request):
    student = request.user.student_profile
    if request.method == 'POST':
        form = CourseRegistrationForm(request.POST)
        if form.is_valid():
            course = form.cleaned_data['course']
            semester = form.cleaned_data['semester']
            session = form.cleaned_data['session']
            try:
                Enrollment.objects.create(student=student, course=course, semester=semester, session=session)
                messages.success(request, 'Course registration completed successfully.')
                return redirect('student_dashboard')
            except Exception as exc:
                messages.error(request, str(exc))
    else:
        form = CourseRegistrationForm()
    return render(request, 'student/register_course.html', {'form': form})


@role_required(User.Roles.STUDENT)
def student_grades(request):
    student = request.user.student_profile
    enrollments = student.enrollments.select_related('course').prefetch_related('grade')
    return render(request, 'student/grades.html', {'enrollments': enrollments})


@role_required(User.Roles.STUDENT)
def student_timetable(request):
    student = request.user.student_profile
    timetable = TimetableEntry.objects.filter(course__enrollments__student=student).select_related('course').distinct()
    return render(request, 'student/timetable.html', {'timetable': timetable})


@role_required(User.Roles.STUDENT)
def student_materials(request):
    student = request.user.student_profile
    materials = Material.objects.filter(course__enrollments__student=student).select_related('course').distinct()
    return render(request, 'student/materials.html', {'materials': materials})


@role_required(User.Roles.LECTURER)
def lecturer_dashboard(request):
    lecturer = getattr(request.user, 'lecturer_profile', None)

    if lecturer is None:
        messages.error(request, 'Your lecturer profile has not been created yet.')
        return redirect('login')

    courses = lecturer.courses.all()
    announcements = Announcement.objects.filter(course__lecturer=lecturer)[:5]
    materials = Material.objects.filter(course__lecturer=lecturer)[:5]

    return render(request, 'lecturer/dashboard.html', {
        'lecturer': lecturer,
        'courses': courses,
        'announcements': announcements,
        'materials': materials,
    })


@role_required(User.Roles.LECTURER)
def upload_material(request):
    lecturer = request.user.lecturer_profile
    if request.method == 'POST':
        form = MaterialForm(request.POST, request.FILES)
        form.fields['course'].queryset = lecturer.courses.all()
        if form.is_valid():
            material = form.save(commit=False)
            material.uploaded_by = request.user
            material.save()
            messages.success(request, 'Material uploaded successfully. Only PDF and DOCX are accepted.')
            return redirect('lecturer_dashboard')
    else:
        form = MaterialForm()
        form.fields['course'].queryset = lecturer.courses.all()
    return render(request, 'lecturer/upload_material.html', {'form': form})


@role_required(User.Roles.LECTURER)
def create_announcement(request):
    lecturer = getattr(request.user, 'lecturer_profile', None)

    if lecturer is None:
        messages.error(request, 'Your lecturer profile has not been created yet.')
        return redirect('login')

    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        form.fields['course'].queryset = lecturer.courses.all()
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.created_by = request.user
            announcement.save()
            messages.success(request, 'Announcement posted successfully.')
            return redirect('lecturer_dashboard')
    else:
        form = AnnouncementForm()
        form.fields['course'].queryset = lecturer.courses.all()

    return render(request, 'lecturer/create_announcement.html', {'form': form})



@role_required(User.Roles.LECTURER)
def manage_grades(request):
    lecturer = getattr(request.user, 'lecturer_profile', None)

    if lecturer is None:
        messages.error(request, 'Your lecturer profile has not been created yet.')
        return redirect('login')

    enrollments = Enrollment.objects.filter(course__lecturer=lecturer).select_related('student__user', 'course', 'grade')
    return render(request, 'lecturer/manage_grades.html', {'enrollments': enrollments})


@role_required(User.Roles.LECTURER)
def update_grade(request, enrollment_id):
    lecturer = request.user.lecturer_profile
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, course__lecturer=lecturer)
    grade_instance = getattr(enrollment, 'grade', None)
    if request.method == 'POST':
        form = GradeForm(request.POST, instance=grade_instance)
        if form.is_valid():
            grade = form.save(commit=False)
            grade.enrollment = enrollment
            grade.save()
            messages.success(request, 'Grade saved successfully.')
            return redirect('manage_grades')
    else:
        form = GradeForm(instance=grade_instance)
    return render(request, 'lecturer/update_grade.html', {'form': form, 'enrollment': enrollment})


@role_required(User.Roles.ADMINISTRATOR)
def admin_dashboard(request):
    context = {
        'users_count': User.objects.count(),
        'students_count': User.objects.filter(role=User.Roles.STUDENT).count(),
        'lecturers_count': User.objects.filter(role=User.Roles.LECTURER).count(),
        'courses_count': Course.objects.count(),
        'enrollments_count': Enrollment.objects.count(),
    }
    return render(request, 'adminpanel/dashboard.html', context)


@role_required(User.Roles.ADMINISTRATOR)
def admin_users(request):
    users = User.objects.all().order_by('role', 'email')
    return render(request, 'adminpanel/users.html', {'users': users})


@role_required(User.Roles.ADMINISTRATOR)
def admin_courses(request):
    courses = Course.objects.select_related('lecturer__user').all()
    return render(request, 'adminpanel/courses.html', {'courses': courses})
