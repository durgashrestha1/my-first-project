# Assuming Skill is your skill model
# assuming Skill model for ManyToMany
from .models import TechnicianProfile, Skill
from .models import TechnicianProfile, Skill
from .models import TechnicianProfile, Skill  # assuming Skill model exists
from django import forms
from .models import JobPost
from .models import TechnicianProfile


class JobPostForm(forms.ModelForm):
    class Meta:
        model = JobPost
        fields = ['title', 'preferred_date', 'budget',
                  'preferred_time', 'location', 'description', 'image']
        widgets = {
            'preferred_date': forms.DateInput(attrs={'type': 'date'}),
            'preferred_time': forms.TimeInput(attrs={'type': 'time'}),
        }


class TechnicianProfileForm(forms.ModelForm):
    class Meta:
        model = TechnicianProfile
        fields = ['full_name', 'email', 'phone', 'address', 'skills',
                  'experience', 'current_location', 'preferred_location', 'profile_photo']
        widgets = {
            'full_name': forms.TextInput(attrs={'readonly': 'readonly'}),
            'email': forms.EmailInput(attrs={'readonly': 'readonly'}),
            'phone': forms.TextInput(attrs={'readonly': 'readonly'}),
            'address': forms.TextInput(attrs={'readonly': 'readonly'}),
        }


class TechnicianProfileEditForm(forms.ModelForm):
    skills = forms.ModelMultipleChoiceField(
        queryset=Skill.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )

    class Meta:
        model = TechnicianProfile
        fields = [
            'full_name', 'phone', 'address',
            'skills', 'experience', 'current_location',
            'preferred_location', 'profile_photo'
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'input-field'}),
            'phone': forms.TextInput(attrs={'class': 'input-field'}),
            'address': forms.TextInput(attrs={'class': 'input-field'}),
            'experience': forms.Textarea(attrs={'class': 'input-field', 'rows': 3}),
            'current_location': forms.TextInput(attrs={'class': 'input-field'}),
            'preferred_location': forms.TextInput(attrs={'class': 'input-field'}),
        }


# class TechnicianProfileEditForm(forms.ModelForm):
#     class Meta:
#         model = TechnicianProfile
#         fields = [
#             'full_name', 'email', 'phone', 'address',
#             'skills',  # ✅ Use the correct field name
#             'experience', 'current_location', 'preferred_location', 'profile_photo'
#         ]
#         widgets = {
#             'full_name': forms.TextInput(attrs={'class': 'input-field'}),
#             'email': forms.EmailInput(attrs={'class': 'input-field'}),
#             'phone': forms.TextInput(attrs={'class': 'input-field'}),
#             'address': forms.TextInput(attrs={'class': 'input-field'}),
#             # ManyToManyField
#             'skills': forms.SelectMultiple(attrs={'class': 'input-field'}),
#             'experience': forms.Textarea(attrs={'class': 'input-field', 'rows': 3}),
#             'current_location': forms.TextInput(attrs={'class': 'input-field'}),
#             'preferred_location': forms.TextInput(attrs={'class': 'input-field'}),
#         }


# class TechnicianProfileEditForm(forms.ModelForm):
#     class Meta:
#         model = TechnicianProfile
#         fields = [
#             'full_name', 'phone', 'address',
#             'skills',  # ✅ Use the correct field name
#             'experience', 'current_location', 'preferred_location', 'profile_photo'
#         ]
#         widgets = {
#             'full_name': forms.TextInput(attrs={'class': 'input-field'}),
#             'phone': forms.TextInput(attrs={'class': 'input-field'}),
#             'address': forms.TextInput(attrs={'class': 'input-field'}),
#             # ManyToManyField
#             'skills': forms.SelectMultiple(attrs={'class': 'input-field'}),
#             'experience': forms.Textarea(attrs={'class': 'input-field', 'rows': 3}),
#             'current_location': forms.TextInput(attrs={'class': 'input-field'}),
#             'preferred_location': forms.TextInput(attrs={'class': 'input-field'}),
#         }
