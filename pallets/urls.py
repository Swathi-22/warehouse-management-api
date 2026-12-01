from django.urls import path
from .views import PalletListView, LoadPalletView, UnloadPalletView, MovementListView
urlpatterns = [
    path("pallets/", PalletListView.as_view(), name="pallet-list"),
    path("pallets/load/", LoadPalletView.as_view(), name="pallet-load"),
    path("pallets/unload/<str:location_code>/", UnloadPalletView.as_view(), name="pallet-unload"),
    path("pallets/movements/", MovementListView.as_view(), name="pallet-movements"),
]
