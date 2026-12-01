from django.urls import path
from .views import LocationListView
urlpatterns = [path("warehouse/locations/", LocationListView.as_view(), name="locations")]
