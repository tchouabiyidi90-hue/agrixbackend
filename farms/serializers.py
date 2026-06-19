from rest_framework import serializers
from .models import Crop, Farm, FarmCrop, SensorDevice, TelemetryReading, Alert

class CropSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crop
        fields = '__all__'

class FarmSerializer(serializers.ModelSerializer):
    class Meta:
        model = Farm
        fields = '__all__'

class FarmCropSerializer(serializers.ModelSerializer):
    crop_details = CropSerializer(source='crop', read_only=True)
    class Meta:
        model = FarmCrop
        fields = '__all__'

class SensorDeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SensorDevice
        fields = '__all__'

class TelemetryReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = TelemetryReading
        fields = '__all__'

class AlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alert
        fields = '__all__'
