from django.conf import settings
from django.db import models
from django.db.models import Q
from warehouse.models import Location

class Pallet(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        UNLOADED = "UNLOADED", "Unloaded"

    pallet_number = models.CharField(max_length=40, unique=True)
    barcode = models.CharField(max_length=80, unique=True)
    product_name = models.CharField(max_length=150)
    quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ACTIVE)
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.PROTECT, related_name="pallets")
    created_at = models.DateTimeField(auto_now_add=True)
    unloaded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["location"], condition=Q(status="ACTIVE", location__isnull=False),
                                    name="one_active_pallet_per_location")
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return self.pallet_number

class PalletMovement(models.Model):
    class Action(models.TextChoices):
        LOAD = "LOAD", "Load"
        UNLOAD = "UNLOAD", "Unload"

    pallet = models.ForeignKey(Pallet, on_delete=models.PROTECT, related_name="movements")
    action = models.CharField(max_length=10, choices=Action.choices)
    source = models.ForeignKey(Location, null=True, blank=True, on_delete=models.PROTECT, related_name="outgoing_movements")
    destination = models.ForeignKey(Location, null=True, blank=True, on_delete=models.PROTECT, related_name="incoming_movements")
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    note = models.CharField(max_length=250, blank=True)
    class Meta:
        ordering = ["-created_at"]
