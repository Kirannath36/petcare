from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Pet


class AccountFlowTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Care for every member")

    def test_registration_creates_user(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "new-owner",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )

        self.assertRedirects(response, reverse("login"))
        self.assertTrue(
            get_user_model().objects.filter(username="new-owner").exists(),
        )

    def test_pet_list_only_shows_signed_in_users_pets(self):
        user_model = get_user_model()
        user = user_model.objects.create_user(
            username="owner",
            password="StrongPass123!",
        )
        other_user = user_model.objects.create_user(
            username="another-owner",
            password="StrongPass123!",
        )
        Pet.objects.create(owner=user, name="Milo", species="Dog")
        Pet.objects.create(owner=other_user, name="Luna", species="Cat")
        self.client.force_login(user)

        response = self.client.get(reverse("pet_list"))

        self.assertContains(response, "Milo")
        self.assertNotContains(response, "Luna")
