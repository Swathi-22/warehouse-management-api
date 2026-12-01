from datetime import timedelta
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from accounts.permissions import IsAdminOrAuditor
from warehouse.models import Location
from pallets.models import Pallet
from .models import DailyWarehouseHistory

class DashboardSummaryView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAuditor]
    def get(self, request):
        total = Location.objects.filter(kind="STORAGE").count()
        occupied = Pallet.objects.filter(status="ACTIVE", location__kind="STORAGE").count()
        free = total - occupied
        return Response({"total_locations": total, "occupied": occupied, "free": free,
                         "occupancy_percentage": round((occupied / total) * 100, 1) if total else 0,
                         "active_pallets": occupied,
                         "unloaded_pallets": Pallet.objects.filter(status="UNLOADED").count()})

class DashboardHistoryView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAuditor]
    def get(self, request):
        since = timezone.localdate() - timedelta(days=6)
        rows = DailyWarehouseHistory.objects.filter(date__gte=since).order_by("date")
        return Response([{"date": x.date, "occupied": x.occupied_count, "free": x.free_count}
                         for x in rows])
