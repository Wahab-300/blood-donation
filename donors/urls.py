from django.urls import path

from . import views

app_name = "donors"

urlpatterns = [
    path("", views.DonorPublicListView.as_view(), name="public"),
    path("manage/", views.DonorListView.as_view(), name="list"),
    path("add/", views.DonorCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", views.DonorUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", views.DonorDeleteView.as_view(), name="delete"),
]
