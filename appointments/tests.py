from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Pet
from .models import Appointment


class AppointmentFlowTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="pet-owner",
            password="StrongPass123!",
        )
        self.other_user = user_model.objects.create_user(
            username="other-owner",
            password="StrongPass123!",
        )
        self.pet = Pet.objects.create(
            owner=self.user,
            name="Milo",
            species="Dog",
        )
        self.other_pet = Pet.objects.create(
            owner=self.other_user,
            name="Luna",
            species="Cat",
        )

    def test_booking_is_saved_for_signed_in_owner(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("appointment_create"),
            {
                "pet": self.pet.pk,
                "service": "checkup",
                "appointment_date": "2027-01-15T10:30",
                "notes": "",
            },
        )

        self.assertRedirects(response, reverse("appointment_list"))
        appointment = Appointment.objects.get()
        self.assertEqual(appointment.owner, self.user)
        self.assertEqual(appointment.pet, self.pet)

    def test_booking_rejects_another_users_pet(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("appointment_create"),
            {
                "pet": self.other_pet.pk,
                "service": "checkup",
                "appointment_date": "2027-01-15T10:30",
                "notes": "",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 0)

    def test_user_cannot_edit_another_users_appointment(self):
        appointment = Appointment.objects.create(
            owner=self.other_user,
            pet=self.other_pet,
            service="grooming",
            appointment_date="2027-01-15T10:30Z",
        )
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("appointment_update", args=[appointment.pk]),
        )

        self.assertEqual(response.status_code, 404)

    def test_appointment_pages_require_login(self):
        response = self.client.get(reverse("appointment_list"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('appointment_list')}",
        )
