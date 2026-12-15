from django import forms

from .models import Donor


class DonorForm(forms.ModelForm):
    class Meta:
        model = Donor
        fields = [
            "name",
            "cell",
            "blood_group",
            "donation_day",
            "donation_time",
            "has_disease",
            "disease_details",
            "photo",
        ]
        widgets = {
            "donation_day": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "donation_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = "form-check-input"
            elif isinstance(widget, forms.Select):
                widget.attrs["class"] = "form-select"
            else:
                widget.attrs["class"] = "form-control"
        self.fields["disease_details"].widget.attrs["rows"] = 3
        self.fields["cell"].widget.attrs["placeholder"] = "03XXXXXXXXX"
        self.fields["photo"].widget.attrs["accept"] = "image/jpeg,image/png,image/webp"

    # If "has disease" is ticked, the details become mandatory.
    def clean(self):
        cleaned_data = super().clean()
        has_disease = cleaned_data.get("has_disease")
        details = (cleaned_data.get("disease_details") or "").strip()
        if has_disease and not details:
            self.add_error("disease_details", "Please describe the disease.")
        return cleaned_data
