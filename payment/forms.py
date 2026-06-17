from django import forms
from .models import TechnicianSubscription

class TechnicianSubscriptionForm(forms.ModelForm):
    class Meta:
        model = TechnicianSubscription
        fields = ['months', 'voucher_image']

    def clean_months(self):
        months = self.cleaned_data['months']
        if months <= 0:
            raise forms.ValidationError("Subscription must be at least 1 month.")
        return months
