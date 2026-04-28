from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Announcement, Course, Enrollment, Grade, LecturerProfile, Material, StudentProfile, TimetableEntry, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'role', 'is_staff', 'is_active')
    ordering = ('email',)
    fieldsets = UserAdmin.fieldsets + (
        ('Portal Role', {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Portal Role', {'fields': ('email', 'role')}),
    )


admin.site.register(StudentProfile)
admin.site.register(LecturerProfile)
admin.site.register(Course)
admin.site.register(Enrollment)
admin.site.register(Grade)
admin.site.register(Material)
admin.site.register(Announcement)
admin.site.register(TimetableEntry)
