from django.db import transaction, IntegrityError
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from accounts.permissions import IsAdminOrTechnician
from warehouse.models import Location
from .models import Pallet, PalletMovement
from .serializers import LoadPalletSerializer, PalletSerializer

class PalletListView(ListAPIView):
    queryset = Pallet.objects.select_related("location").all()
    serializer_class = PalletSerializer
    permission_classes = [IsAuthenticated]

class LoadPalletView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrTechnician]
    def post(self, request):
        serializer = LoadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            with transaction.atomic():
                destination = Location.objects.select_for_update().get(code=data["destination_code"], kind="STORAGE")
                if Pallet.objects.filter(location=destination, status=Pallet.Status.ACTIVE).exists():
                    return Response({"detail": "Location is already occupied."}, status=409)
                transfer = Location.objects.get(code="A1", kind="TRANSFER")
                pallet = Pallet.objects.create(
                    pallet_number=data["pallet_number"], barcode=data["barcode"],
                    product_name=data["product_name"], quantity=data["quantity"],
                    status=Pallet.Status.ACTIVE, location=destination)
                PalletMovement.objects.create(pallet=pallet, action="LOAD", source=transfer,
                    destination=destination, performed_by=request.user)
        except IntegrityError:
            return Response({"detail": "Pallet number, barcode or destination is already in use."}, status=409)
        return Response(PalletSerializer(pallet).data, status=status.HTTP_201_CREATED)

class UnloadPalletView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrTechnician]
    def post(self, request, location_code):
        code = location_code.upper()
        try:
            with transaction.atomic():
                location = Location.objects.select_for_update().get(code=code, kind="STORAGE")
                pallet = Pallet.objects.select_for_update().get(location=location, status=Pallet.Status.ACTIVE)
                transfer = Location.objects.get(code="A1", kind="TRANSFER")
                PalletMovement.objects.create(pallet=pallet, action="UNLOAD", source=location,
                    destination=transfer, performed_by=request.user)
                pallet.location = None
                pallet.status = Pallet.Status.UNLOADED
                pallet.unloaded_at = timezone.now()
                pallet.save(update_fields=["location", "status", "unloaded_at"])
        except Location.DoesNotExist:
            return Response({"detail": "Storage location not found."}, status=404)
        except Pallet.DoesNotExist:
            return Response({"detail": "No active pallet exists at this location."}, status=404)
        return Response({"detail": f"Pallet {pallet.pallet_number} unloaded successfully."})

class MovementListView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        rows = PalletMovement.objects.select_related("pallet", "source", "destination", "performed_by")[:100]
        return Response([{"id": x.id, "pallet_number": x.pallet.pallet_number, "action": x.action,
                          "source": x.source.code if x.source else None,
                          "destination": x.destination.code if x.destination else None,
                          "performed_by": x.performed_by.username, "created_at": x.created_at}
                         for x in rows])
