from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

class Crop(models.Model):
    name = models.CharField(max_length=100, unique=True)
    optimal_moisture_min = models.FloatField(help_text="Minimum optimal soil moisture (%)", default=20.0)
    optimal_moisture_max = models.FloatField(help_text="Maximum optimal soil moisture (%)", default=60.0)
    optimal_temp_min = models.FloatField(help_text="Minimum optimal temperature (°C)", default=20.0)
    optimal_temp_max = models.FloatField(help_text="Maximum optimal temperature (°C)", default=30.0)
    optimal_humidity_min = models.FloatField(help_text="Minimum optimal humidity (%)", default=40.0)
    optimal_humidity_max = models.FloatField(help_text="Maximum optimal humidity (%)", default=80.0)
    danger_moisture_min = models.FloatField(help_text="Critical minimum soil moisture (%)", default=10.0)
    danger_moisture_max = models.FloatField(help_text="Critical maximum soil moisture (%)", default=80.0)
    danger_temp_min = models.FloatField(help_text="Critical minimum temperature (°C)", default=15.0)
    danger_temp_max = models.FloatField(help_text="Critical maximum temperature (°C)", default=40.0)
    danger_humidity_min = models.FloatField(help_text="Critical minimum humidity (%)", default=30.0)
    danger_humidity_max = models.FloatField(help_text="Critical maximum humidity (%)", default=95.0)
    associated_diseases = models.TextField(blank=True, null=True, help_text="Common diseases for this crop and their conditions")
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class Farm(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='farms')
    name = models.CharField(max_length=255)
    latitude = models.FloatField()
    longitude = models.FloatField()
    location_name = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.owner.username})"

class FarmCrop(models.Model):
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='crops')
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE)
    planting_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=50, default='active', choices=[
        ('active', 'Active'),
        ('harvested', 'Harvested'),
        ('failed', 'Failed'),
    ])

    def __str__(self):
        return f"{self.crop.name} at {self.farm.name}"

class SensorDevice(models.Model):
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='sensors')
    device_id = models.CharField(max_length=100, unique=True)
    device_type = models.CharField(max_length=50, default='soil_moisture')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.device_type} - {self.device_id}"

class TelemetryReading(models.Model):
    device = models.ForeignKey(SensorDevice, on_delete=models.CASCADE, related_name='readings')
    soil_moisture = models.FloatField(null=True, blank=True)
    humidity = models.FloatField(null=True, blank=True)
    temperature = models.FloatField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Reading from {self.device.device_id} at {self.timestamp}"

class Alert(models.Model):
    SEVERITY_CHOICES = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('critical', 'Critical'),
    ]
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='alerts')
    crop = models.ForeignKey(FarmCrop, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=255)
    message = models.TextField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='info')
    is_resolved = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.severity.upper()}: {self.title} at {self.farm.name}"

def check_for_alerts(reading):
    farm = reading.device.farm
    # Get active crops for this farm
    farm_crops = FarmCrop.objects.filter(farm=farm, status='active')
    
    for farm_crop in farm_crops:
        crop = farm_crop.crop
        alerts_to_create = []

        # Check Soil Moisture
        if reading.soil_moisture is not None:
            if reading.soil_moisture < crop.danger_moisture_min:
                alerts_to_create.append({
                    'title': f'Critical Low Moisture: {crop.name}',
                    'message': f'Soil moisture is at {reading.soil_moisture}%, which is below the critical threshold of {crop.danger_moisture_min}%. Irrigation is urgently needed.',
                    'severity': 'critical'
                })
            elif reading.soil_moisture > crop.danger_moisture_max:
                alerts_to_create.append({
                    'title': f'Critical High Moisture: {crop.name}',
                    'message': f'Soil moisture is at {reading.soil_moisture}%, exceeding the danger limit of {crop.danger_moisture_max}%. Risk of root rot and diseases.',
                    'severity': 'critical'
                })

        # Check Temperature (Disabled for defense)
        # if reading.temperature is not None:
        #     if reading.temperature < crop.danger_temp_min:
        #         alerts_to_create.append({
        #             'title': f'Critical Low Temperature: {crop.name}',
        #             'message': f'Temperature dropped to {reading.temperature}°C. Danger of frost or growth retardation.',
        #             'severity': 'critical'
        #         })
        #     elif reading.temperature > crop.danger_temp_max:
        #         alerts_to_create.append({
        #             'title': f'Critical Heat Stress: {crop.name}',
        #             'message': f'Temperature reached {reading.temperature}°C. High risk of wilting and heat stress.',
        #             'severity': 'critical'
        #         })
        #
        # # Check Humidity (Disabled for defense)
        # if reading.humidity is not None:
        #     if reading.humidity < crop.danger_humidity_min:
        #         alerts_to_create.append({
        #             'title': f'Critical Low Humidity: {crop.name}',
        #             'message': f'Atmospheric humidity dropped to {reading.humidity}%. Stressful for {crop.name}.',
        #             'severity': 'critical'
        #         })
        #     elif reading.humidity > crop.danger_humidity_max:
        #         alerts_to_create.append({
        #             'title': f'Critical High Humidity: {crop.name}',
        #             'message': f'Atmospheric humidity reached {reading.humidity}%. High risk of fungal diseases.',
        #             'severity': 'critical'
        #         })

        # Create alerts and link to the specific FarmCrop
        for alert_data in alerts_to_create:
            # Check if a similar unresolved alert already exists to avoid spam
            existing = Alert.objects.filter(
                farm=farm, 
                crop=farm_crop, 
                title=alert_data['title'], 
                is_resolved=False
            ).exists()
            
            if not existing:
                Alert.objects.create(
                    farm=farm,
                    crop=farm_crop,
                    title=alert_data['title'],
                    message=alert_data['message'],
                    severity=alert_data['severity']
                )

@receiver(post_save, sender=TelemetryReading)
def broadcast_telemetry(sender, instance, created, **kwargs):
    if created:
        # Check and generate alerts first
        check_for_alerts(instance)
        
        channel_layer = get_channel_layer()
        farm_id = instance.device.farm.id
        async_to_sync(channel_layer.group_send)(
            f'farm_{farm_id}',
            {
                'type': 'farm_message',
                'message': {
                    'type': 'telemetry',
                    'data': {
                        'soil_moisture': instance.soil_moisture,
                        'humidity': instance.humidity,
                        'temperature': instance.temperature,
                        'timestamp': instance.timestamp.isoformat(),
                    }
                }
            }
        )

@receiver(post_save, sender=Alert)
def broadcast_alert(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        farm_id = instance.farm.id
        async_to_sync(channel_layer.group_send)(
            f'farm_{farm_id}',
            {
                'type': 'farm_message',
                'message': {
                    'type': 'alert',
                    'data': {
                        'title': instance.title,
                        'message': instance.message,
                        'severity': instance.severity,
                        'timestamp': instance.timestamp.isoformat(),
                    }
                }
            }
        )
