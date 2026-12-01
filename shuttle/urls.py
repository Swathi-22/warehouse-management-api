from django.urls import path
from .views import ShuttleListView
urlpatterns = [path("shuttles/", ShuttleListView.as_view(), name="shuttles")]
