from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Farm, TelemetryReading, Alert
from .serializers import FarmSerializer, TelemetryReadingSerializer, AlertSerializer

class FarmListCreateView(generics.ListCreateAPIView):
    serializer_class = FarmSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Farm.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class TelemetryReadingCreateView(generics.CreateAPIView):
    queryset = TelemetryReading.objects.all()
    serializer_class = TelemetryReadingSerializer
    # In a real scenario, this might use device-based authentication
    permission_classes = [permissions.AllowAny] 

class AlertListView(generics.ListAPIView):
    serializer_class = AlertSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Alert.objects.filter(farm__owner=self.request.user)
