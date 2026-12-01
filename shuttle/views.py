from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.serializers import ModelSerializer
from .models import Shuttle

class ShuttleSerializer(ModelSerializer):
    class Meta:
        model = Shuttle
        fields = ["id", "shuttle_id", "status", "battery_percentage", "updated_at"]

class ShuttleListView(ListAPIView):
    queryset = Shuttle.objects.all()
    serializer_class = ShuttleSerializer
    permission_classes = [IsAuthenticated]
