import os
import uuid

from django.core.validators import FileExtensionValidator, RegexValidator
from django.db import models
from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver

from .validators import validate_image_size


def donor_photo_path(instance, filename):
    """Save uploads under a random name to avoid collisions and unsafe names."""
    ext = os.path.splitext(filename)[1].lower()
    return f"donors/photos/{uuid.uuid4().hex}{ext}"


class Donor(models.Model):

    class BloodGroup(models.TextChoices):
        A_POS = "A+", "A+"
        A_NEG = "A-", "A-"
        B_POS = "B+", "B+"
        B_NEG = "B-", "B-"
        AB_POS = "AB+", "AB+"
        AB_NEG = "AB-", "AB-"
        O_POS = "O+", "O+"
        O_NEG = "O-", "O-"

    phone_validator = RegexValidator(
        regex=r"^03\d{9}$",
        message="Enter a valid number in the format 03XXXXXXXXX.",
    )

    name = models.CharField(max_length=100)
    cell = models.CharField(max_length=11, unique=True, validators=[phone_validator])
    blood_group = models.CharField(max_length=3, choices=BloodGroup.choices)
    donation_day = models.DateField()
    donation_time = models.TimeField()
    has_disease = models.BooleanField(default=False)
    disease_details = models.TextField(blank=True)
    photo = models.ImageField(
        upload_to=donor_photo_path,
        blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png", "webp"]),
            validate_image_size,
        ],
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.blood_group})"


@receiver(post_delete, sender=Donor)
def delete_photo_when_donor_deleted(sender, instance, **kwargs):
    if instance.photo:
        instance.photo.delete(save=False)


@receiver(pre_save, sender=Donor)
def delete_old_photo_when_replaced(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old_photo = Donor.objects.get(pk=instance.pk).photo
    except Donor.DoesNotExist:
        return
    if old_photo and old_photo != instance.photo:
        old_photo.delete(save=False)
