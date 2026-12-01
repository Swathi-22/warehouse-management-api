from rest_framework import serializers
from .models import Pallet
from warehouse.models import Location

class LoadPalletSerializer(serializers.Serializer):
    pallet_number = serializers.CharField(max_length=40)
    barcode = serializers.CharField(max_length=80)
    product_name = serializers.CharField(max_length=150)
    quantity = serializers.IntegerField(min_value=1)
    destination_code = serializers.CharField(max_length=2)

    def validate_destination_code(self, value):
        value = value.upper()
        try:
            location = Location.objects.get(code=value, kind=Location.Kind.STORAGE)
        except Location.DoesNotExist:
            raise serializers.ValidationError("Choose a valid storage location (A1 is not a storage location).")
        if Pallet.objects.filter(location=location, status=Pallet.Status.ACTIVE).exists():
            raise serializers.ValidationError("This location is already occupied.")
        self.context["destination"] = location
        return value

    def validate_pallet_number(self, value):
        if Pallet.objects.filter(pallet_number=value).exists():
            raise serializers.ValidationError("Pallet number already exists.")
        return value

    def validate_barcode(self, value):
        if Pallet.objects.filter(barcode=value).exists():
            raise serializers.ValidationError("Barcode already exists.")
        return value

class PalletSerializer(serializers.ModelSerializer):
    location_code = serializers.CharField(source="location.code", read_only=True, allow_null=True)
    class Meta:
        model = Pallet
        fields = ["id", "pallet_number", "barcode", "product_name", "quantity",
                  "status", "location_code", "created_at", "unloaded_at"]
