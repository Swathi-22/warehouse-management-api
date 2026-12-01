from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .serializers import WmsTokenSerializer

class LoginView(TokenObtainPairView):
    serializer_class = WmsTokenSerializer

class MeView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        u = request.user
        return Response({"id": u.id, "username": u.username, "role": u.role,
                         "email": u.email, "first_name": u.first_name})
