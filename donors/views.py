from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from .forms import DonorForm
from .models import Donor
from django.db.models import Q
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class DonorListView(StaffRequiredMixin, ListView):
    model = Donor
    template_name = "donors/donor_list.html"
    context_object_name = "donors"
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get("q", "").strip()
        group = self.request.GET.get("group", "")

        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) | Q(cell__icontains=query)
            )
        if group in Donor.BloodGroup.values:
            queryset = queryset.filter(blood_group=group)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        all_donors = Donor.objects.all()
        context["total_donors"] = all_donors.count()
        context["healthy_donors"] = all_donors.filter(has_disease=False).count()
        context["blood_groups"] = (
            all_donors.order_by().values("blood_group").distinct().count()
        )

        context["query"] = self.request.GET.get("q", "")
        context["selected_group"] = self.request.GET.get("group", "")
        context["group_choices"] = Donor.BloodGroup.choices

        params = self.request.GET.copy()
        params.pop("page", None)
        context["querystring"] = params.urlencode()
        return context


class DonorCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = Donor
    form_class = DonorForm
    template_name = "donors/donor_form.html"
    success_url = reverse_lazy("donors:list")
    success_message = "Donor registered successfully."


class DonorUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Donor
    form_class = DonorForm
    template_name = "donors/donor_form.html"
    success_url = reverse_lazy("donors:list")
    success_message = "Donor updated successfully."


class DonorDeleteView(StaffRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Donor
    template_name = "donors/donor_confirm_delete.html"
    success_url = reverse_lazy("donors:list")
    success_message = "Donor deleted successfully."


class DonorPublicListView(ListView):
    model = Donor
    template_name = "donors/public_list.html"
    context_object_name = "donors"
    paginate_by = 12

    def get_queryset(self):
        queryset = Donor.objects.filter(has_disease=False)
        group = self.request.GET.get("group", "")
        if group in Donor.BloodGroup.values:
            queryset = queryset.filter(blood_group=group)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["group_choices"] = Donor.BloodGroup.choices
        context["selected_group"] = self.request.GET.get("group", "")
        params = self.request.GET.copy()
        params.pop("page", None)
        context["querystring"] = params.urlencode()
        return context
