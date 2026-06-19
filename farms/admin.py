from django.contrib import admin
from .models import Crop, Farm, FarmCrop, SensorDevice, TelemetryReading, Alert

@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = (
        'name', 
        'optimal_moisture_min', 'optimal_moisture_max', 
        'optimal_temp_min', 'optimal_temp_max', 
        'optimal_humidity_min', 'optimal_humidity_max'
    )
    search_fields = ('name',)

@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'latitude', 'longitude', 'location_name', 'created_at')
    list_filter = ('owner', 'created_at')
    search_fields = ('name', 'location_name', 'owner__username')

@admin.register(FarmCrop)
class FarmCropAdmin(admin.ModelAdmin):
    list_display = ('farm', 'crop', 'planting_date', 'status')
    list_filter = ('status', 'crop')
    search_fields = ('farm__name', 'crop__name')

@admin.register(SensorDevice)
class SensorDeviceAdmin(admin.ModelAdmin):
    list_display = ('device_id', 'farm', 'device_type', 'is_active')
    list_filter = ('device_type', 'is_active')
    search_fields = ('device_id', 'farm__name')

@admin.register(TelemetryReading)
class TelemetryReadingAdmin(admin.ModelAdmin):
    list_display = ('device', 'soil_moisture', 'humidity', 'temperature', 'timestamp')
    list_filter = ('device__device_type', 'timestamp')
    search_fields = ('device__device_id',)

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ('title', 'farm', 'severity', 'is_resolved', 'timestamp')
    list_filter = ('severity', 'is_resolved', 'timestamp')
    search_fields = ('title', 'message', 'farm__name')
