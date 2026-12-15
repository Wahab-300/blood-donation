from django.contrib import admin

from .models import Donor


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "cell",
        "blood_group",
        "donation_day",
        "donation_time",
        "has_disease",
    )
    list_filter = ("blood_group", "has_disease", "donation_day")
    search_fields = ("name", "cell")
    ordering = ("-donation_day",)
    readonly_fields = ("created_at", "updated_at")
