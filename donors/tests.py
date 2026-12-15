from datetime import date, time

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Donor


def make_donor(**kwargs):
    data = {
        "name": "Ali Khan",
        "cell": "03001234567",
        "blood_group": "O+",
        "donation_day": date(2026, 12, 1),
        "donation_time": time(10, 0),
    }
    data.update(kwargs)
    return Donor.objects.create(**data)


class DonorModelTests(TestCase):
    def test_str_shows_name_and_group(self):
        self.assertEqual(str(make_donor()), "Ali Khan (O+)")

    def test_invalid_phone_is_rejected(self):
        donor = Donor(
            name="Bad Phone",
            cell="12345",
            blood_group="A+",
            donation_day=date(2026, 12, 1),
            donation_time=time(9, 0),
        )
        with self.assertRaises(ValidationError):
            donor.full_clean()


class DonorViewTests(TestCase):
    def setUp(self):
        User.objects.create_user("tester", password="pass12345!", is_staff=True)

    def login(self):
        self.client.login(username="tester", password="pass12345!")

    def test_list_requires_login(self):
        response = self.client.get(reverse("donors:list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_list_shows_donors_when_logged_in(self):
        make_donor()
        self.login()
        response = self.client.get(reverse("donors:list"))
        self.assertContains(response, "Ali Khan")

    def test_create_donor(self):
        self.login()
        response = self.client.post(
            reverse("donors:create"),
            {
                "name": "Sara Ahmed",
                "cell": "03211234567",
                "blood_group": "B+",
                "donation_day": "2026-12-20",
                "donation_time": "10:00",
            },
        )
        self.assertRedirects(response, reverse("donors:list"))
        self.assertEqual(Donor.objects.count(), 1)

    def test_filter_by_blood_group(self):
        make_donor()
        make_donor(name="Sara Ahmed", cell="03007654321", blood_group="A+")
        self.login()
        response = self.client.get(reverse("donors:list"), {"group": "A+"})
        self.assertContains(response, "Sara Ahmed")
        self.assertNotContains(response, "Ali Khan")

    def test_disease_requires_details(self):
        self.login()
        response = self.client.post(
            reverse("donors:create"),
            {
                "name": "Sick Donor",
                "cell": "03331234567",
                "blood_group": "O-",
                "donation_day": "2026-12-20",
                "donation_time": "10:00",
                "has_disease": "on",
                "disease_details": "",
            },
        )
        self.assertEqual(Donor.objects.count(), 0)
        self.assertContains(response, "Please describe the disease.")

    def test_public_page_open_to_everyone(self):
        make_donor()
        response = self.client.get(reverse("donors:public"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ali Khan")
        self.assertNotContains(response, "03001234567")

    def test_public_page_hides_donors_with_disease(self):
        make_donor(
            name="Sick Donor",
            cell="03111111111",
            has_disease=True,
            disease_details="Flu",
        )
        response = self.client.get(reverse("donors:public"))
        self.assertNotContains(response, "Sick Donor")

    def test_non_staff_cannot_manage(self):
        User.objects.create_user("normal", password="pass12345!")
        self.client.login(username="normal", password="pass12345!")
        response = self.client.get(reverse("donors:list"))
        self.assertEqual(response.status_code, 403)
