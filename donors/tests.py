from datetime import date, time

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Donor
import os
import shutil
import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image

from .validators import validate_image_size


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


def make_image(name="photo.png"):
    buffer = BytesIO()
    Image.new("RGB", (50, 50), "red").save(buffer, format="PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


TEMP_MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class DonorPhotoTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        User.objects.create_user("tester", password="pass12345!", is_staff=True)
        self.client.login(username="tester", password="pass12345!")

    def post_donor(self, photo):
        return self.client.post(
            reverse("donors:create"),
            {
                "name": "Photo Donor",
                "cell": "03451234567",
                "blood_group": "A+",
                "donation_day": "2026-12-20",
                "donation_time": "10:00",
                "photo": photo,
            },
        )

    def test_valid_photo_is_saved_with_safe_name(self):
        self.post_donor(make_image("my photo.png"))
        donor = Donor.objects.get()
        self.assertTrue(donor.photo.name.startswith("donors/photos/"))
        self.assertTrue(donor.photo.name.endswith(".png"))
        self.assertNotIn("my photo", donor.photo.name)

    def test_non_image_extension_rejected(self):
        bad = SimpleUploadedFile("notes.txt", b"hello", content_type="text/plain")
        self.post_donor(bad)
        self.assertEqual(Donor.objects.count(), 0)

    def test_fake_image_rejected(self):
        fake = SimpleUploadedFile(
            "fake.png", b"not really an image", content_type="image/png"
        )
        self.post_donor(fake)
        self.assertEqual(Donor.objects.count(), 0)

    def test_oversized_image_rejected(self):
        class FakeFile:
            size = 3 * 1024 * 1024

        with self.assertRaises(ValidationError):
            validate_image_size(FakeFile())

    def test_photo_file_removed_when_donor_deleted(self):
        donor = make_donor(photo=make_image())
        path = donor.photo.path
        self.assertTrue(os.path.exists(path))
        donor.delete()
        self.assertFalse(os.path.exists(path))
