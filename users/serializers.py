from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Profile
from farms.models import Farm, Crop, FarmCrop

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ('plant_type', 'latitude', 'longitude', 'location_name', 'is_onboarded')

class UserSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(required=False)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'profile')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        profile_data = validated_data.pop('profile', {})
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        # Profile is created via signals, so we just update it
        if profile_data:
            profile = user.profile
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()
            # Ensure farm exists
            self._sync_farm_and_crop(user, profile)
        return user

    def _sync_farm_and_crop(self, user, profile):
        # Create a default farm if none exists
        farm, created = Farm.objects.get_or_create(
            owner=user,
            defaults={
                'name': f"{user.username}'s Farm",
                'latitude': profile.latitude,
                'longitude': profile.longitude,
                'location_name': profile.location_name
            }
        )
        if not created:
            # Update farm location if it changed
            farm.latitude = profile.latitude
            farm.longitude = profile.longitude
            farm.location_name = profile.location_name
            farm.save()

        # Sync the crop
        plant_type = profile.plant_type
        try:
            # Try exact match first, then case-insensitive
            crop_obj = Crop.objects.filter(name__iexact=plant_type).first()
            if crop_obj:
                # Ensure FarmCrop exists
                FarmCrop.objects.get_or_create(farm=farm, crop=crop_obj)
                # Mark as onboarded if a crop was successfully linked OR if they explicitly finished
                profile.is_onboarded = True
                profile.save()
        except Exception:
            pass

    def update(self, instance, validated_data):
        profile_data = validated_data.pop('profile', {})
        instance.username = validated_data.get('username', instance.username)
        instance.email = validated_data.get('email', instance.email)
        if 'password' in validated_data:
            instance.set_password(validated_data['password'])
        instance.save()

        if profile_data:
            profile = instance.profile
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()
            self._sync_farm_and_crop(instance, profile)
        return instance
