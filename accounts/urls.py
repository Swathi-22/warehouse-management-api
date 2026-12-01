from django.urls import path
from .views_admin import UserListCreateView, UserDetailView

urlpatterns = [
    path("users/", UserListCreateView.as_view(), name="users"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="user-detail"),
]
