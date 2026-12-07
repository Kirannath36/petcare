from django import forms

from .models import Appointment


class AppointmentForm(forms.ModelForm):
    appointment_date = forms.DateTimeField(
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
    )

    class Meta:
        model = Appointment
        fields = ["pet", "service", "appointment_date", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
        }