from django.core.validators import RegexValidator
from django.db import models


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

# valid date text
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

    created_at = models.DateTimeField(auto_now_add=True) # set once, when record is created
    updated_at = models.DateTimeField(auto_now=True) # updated every time the record is saved.

    class Meta: # holds settings about the model as a whole
        ordering = ["-created_at"] # sets default sort order, and (-) means descending

    def __str__(self):
        return f"{self.name} ({self.blood_group})"