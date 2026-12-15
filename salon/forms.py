from django import forms
from django.utils import timezone
from .models import Appointment, Service, StaffMember

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["service", "staff_member", "appointment_date", "appointment_time", "notes"]
        widgets = {
            "appointment_date": forms.DateInput(attrs={"type": "date"}),
            "appointment_time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Any preferences or requests?"}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.filter(is_active=True)
        self.fields["staff_member"].queryset = StaffMember.objects.filter(is_active=True)
    def clean_appointment_date(self):
        value = self.cleaned_data["appointment_date"]
        if value < timezone.localdate():
            raise forms.ValidationError("Appointments cannot be booked in the past.")
        return value

class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ["name", "description", "duration_minutes", "price", "image", "is_active"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }
