from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Announcement, Course, Grade, Material


class StyledAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))


class CourseRegistrationForm(forms.Form):
    course = forms.ModelChoiceField(
        queryset=Course.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    semester = forms.ChoiceField(
        choices=[('First Semester', 'First Semester'), ('Second Semester', 'Second Semester')],
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    session = forms.CharField(initial='2025/2026', widget=forms.TextInput(attrs={'class': 'form-control'}))


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ['course', 'title', 'file']
        widgets = {
            'course': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'file': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['course', 'title', 'message']
        widgets = {
            'course': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ['value']
        widgets = {
            'value': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100, 'step': '0.01'}),
        }
