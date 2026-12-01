from rest_framework import serializers
from .models import Location
from pallets.models import Pallet

class LocationSerializer(serializers.ModelSerializer):
    occupied = serializers.SerializerMethodField()
    pallet = serializers.SerializerMethodField()
    class Meta:
        model = Location
        fields = ["id", "code", "kind", "occupied", "pallet"]
    def get_occupied(self, obj):
        return Pallet.objects.filter(location=obj, status=Pallet.Status.ACTIVE).exists()
    def get_pallet(self, obj):
        p = Pallet.objects.filter(location=obj, status=Pallet.Status.ACTIVE).first()
        if not p:
            return None
        return {"id": p.id, "pallet_number": p.pallet_number, "barcode": p.barcode,
                "product_name": p.product_name, "quantity": p.quantity}
