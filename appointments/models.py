from django.conf import settings
from django.db import models

from accounts.models import Pet


class Appointment(models.Model):
    SERVICE_CHOICES = [
        ("checkup", "General checkup"),
        ("vaccination", "Vaccination"),
        ("grooming", "Grooming"),
        ("dental", "Dental care"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="appointments",
    )
    pet = models.ForeignKey(
        Pet,
        on_delete=models.CASCADE,
        related_name="appointments",
    )
    service = models.CharField(max_length=20, choices=SERVICE_CHOICES)
    appointment_date = models.DateTimeField()
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["appointment_date"]

    def __str__(self):
        return f"{self.pet.name}: {self.get_service_display()} on {self.appointment_date:%Y-%m-%d %H:%M}"