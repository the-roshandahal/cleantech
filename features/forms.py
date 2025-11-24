from django import forms
from django.utils import timezone
from datetime import datetime, timedelta
from .models import SupervisorAction, Project, GeneralMember, DailyAssignment

class GeneralMemberForm(forms.ModelForm):
    class Meta:
        model = GeneralMember
        fields = ['name', 'phone_number']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter member name'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter phone number'}),
        }

class ProjectForm(forms.ModelForm):
    # Remove the assigned_dates field from the form - we'll handle it differently
    class Meta:
        model = Project
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter project name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Enter project description'}),
        }

class DailyAssignmentForm(forms.ModelForm):
    class Meta:
        model = DailyAssignment
        fields = ['members']
        widgets = {
            'members': forms.SelectMultiple(attrs={'class': 'form-control', 'size': '6'}),
        }
class SupervisorActionForm(forms.ModelForm):
    class Meta:
        model = SupervisorAction
        fields = ['action_type', 'notes']  # Remove project from fields since we set it automatically
        widgets = {
            'action_type': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional notes...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make action_type required
        self.fields['action_type'].required = True