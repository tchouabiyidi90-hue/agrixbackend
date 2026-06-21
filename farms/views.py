from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Farm, TelemetryReading, Alert, SensorDevice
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

class LatestTelemetryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        farm = Farm.objects.filter(owner=request.user).first()
        if not farm:
            return Response({'error': 'No farm found'}, status=status.HTTP_404_NOT_FOUND)
        latest = TelemetryReading.objects.filter(device__farm=farm).first()
        if not latest:
            return Response({'error': 'No readings yet'}, status=status.HTTP_404_NOT_FOUND)
        return Response(TelemetryReadingSerializer(latest).data)

class TelemetrySimulateView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        import random
        from .models import SensorDevice, Crop, FarmCrop
        device_id = request.data.get('device_id', 'AGRIX-IOT-001')
        try:
            device = SensorDevice.objects.get(device_id=device_id)
            farm = device.farm

            # Auto-setup: Ensure Cocoa crop is seeded and linked to farm
            cocoa, _ = Crop.objects.get_or_create(
                name='Cocoa',
                defaults={
                    'optimal_humidity_max': 80.0,
                    'danger_humidity_max': 85.0,
                    'associated_diseases': 'Cocoa Black Pod Disease',
                    'description': 'A tropical crop sensitive to high humidity.',
                }
            )
            FarmCrop.objects.get_or_create(farm=farm, crop=cocoa, defaults={'status': 'active'})

            reading = TelemetryReading.objects.create(
                device=device,
                soil_moisture=request.data.get('soil_moisture', random.uniform(35.0, 50.0)),
                humidity=request.data.get('humidity', random.uniform(70.0, 80.0)),
                temperature=request.data.get('temperature', random.uniform(24.0, 26.0)),
            )
            return Response({
                'status': 'success',
                'reading': TelemetryReadingSerializer(reading).data
            })
        except SensorDevice.DoesNotExist:
            return Response({'error': 'Device not found'}, status=status.HTTP_404_NOT_FOUND)
