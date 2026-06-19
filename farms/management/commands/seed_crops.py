from django.core.management.base import BaseCommand
from farms.models import Crop

class Command(BaseCommand):
    help = 'Seed the database with initial crop data and thresholds'

    def handle(self, *args, **kwargs):
        crops_data = [
            {
                'name': 'Cassava',
                'optimal_moisture_min': 30.0,
                'optimal_moisture_max': 50.0,
                'optimal_temp_min': 25.0,
                'optimal_temp_max': 29.0,
                'optimal_humidity_min': 60.0,
                'optimal_humidity_max': 80.0,
                'danger_moisture_min': 15.0,
                'danger_moisture_max': 70.0,
                'danger_temp_min': 18.0,
                'danger_temp_max': 35.0,
                'danger_humidity_min': 40.0,
                'danger_humidity_max': 95.0,
                'associated_diseases': 'Cassava Mosaic Disease (CMD): High humidity and whitefly presence.\nCassava Brown Streak Disease (CBSD): Temperature fluctuations.',
                'description': 'A staple root crop in tropical regions.'
            },
            {
                'name': 'Tomato',
                'optimal_moisture_min': 40.0,
                'optimal_moisture_max': 70.0,
                'optimal_temp_min': 18.0,
                'optimal_temp_max': 25.0,
                'optimal_humidity_min': 50.0,
                'optimal_humidity_max': 70.0,
                'danger_moisture_min': 20.0,
                'danger_moisture_max': 90.0,
                'danger_temp_min': 10.0,
                'danger_temp_max': 35.0,
                'danger_humidity_min': 30.0,
                'danger_humidity_max': 90.0,
                'associated_diseases': 'Early Blight: High humidity and warm temperatures.\nLate Blight: Cool, wet weather.\nFusarium Wilt: Warm soil temperatures.',
                'description': 'Highly sensitive vegetable crop requiring careful moisture management.'
            },
            {
                'name': 'Potato',
                'optimal_moisture_min': 60.0,
                'optimal_moisture_max': 80.0,
                'optimal_temp_min': 15.0,
                'optimal_temp_max': 20.0,
                'optimal_humidity_min': 70.0,
                'optimal_humidity_max': 90.0,
                'danger_moisture_min': 30.0,
                'danger_moisture_max': 95.0,
                'danger_temp_min': 5.0,
                'danger_temp_max': 30.0,
                'danger_humidity_min': 50.0,
                'danger_humidity_max': 100.0,
                'associated_diseases': 'Late Blight (Phytophthora infestans): Periods of high humidity (>90%) and temperatures between 15-20°C.\nCommon Scab: Dry soil during tuber initiation.',
                'description': 'Tubers require consistent moisture and cool temperatures.'
            },
            {
                'name': 'Cocoa',
                'optimal_moisture_min': 50.0,
                'optimal_moisture_max': 70.0,
                'optimal_temp_min': 21.0,
                'optimal_temp_max': 32.0,
                'optimal_humidity_min': 70.0,
                'optimal_humidity_max': 85.0,
                'danger_moisture_min': 35.0,
                'danger_moisture_max': 85.0,
                'danger_temp_min': 15.0,
                'danger_temp_max': 38.0,
                'danger_humidity_min': 60.0,
                'danger_humidity_max': 95.0,
                'associated_diseases': 'Black Pod Disease (Phytophthora): High humidity and excessive moisture.\nMirids: Warm and humid conditions.',
                'description': 'Sensitive tree crop requiring consistent tropical conditions.'
            }
        ]

        for data in crops_data:
            crop, created = Crop.objects.update_or_create(
                name=data['name'],
                defaults=data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created crop: {crop.name}'))
            else:
                self.stdout.write(self.style.SUCCESS(f'Updated crop: {crop.name}'))
