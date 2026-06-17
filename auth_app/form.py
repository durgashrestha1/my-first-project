from django import forms
from .models import Customer, Technician

class CustomerRegistrationForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['full_name', 'email', 'phone', 'password']
        widgets = {
            'password': forms.PasswordInput(),
        }

class TechnicianRegistrationForm(forms.ModelForm):
    class Meta:
        model = Technician
        fields = ['full_name', 'email', 'phone', 'address', 'password']
        widgets = {
            'password': forms.PasswordInput(),
        }

class ProfileImageForm(forms.Form):
    image = forms.ImageField(label='Upload Profile Image')
