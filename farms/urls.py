from django.urls import path
from .views import FarmListCreateView, TelemetryReadingCreateView, AlertListView, TelemetrySimulateView, LatestTelemetryView

urlpatterns = [
    path('', FarmListCreateView.as_view(), name='farm-list-create'),
    path('telemetry/', TelemetryReadingCreateView.as_view(), name='telemetry-create'),
    path('alerts/', AlertListView.as_view(), name='alert-list'),
    path('simulate/', TelemetrySimulateView.as_view(), name='telemetry-simulate'),
    path('latest/', LatestTelemetryView.as_view(), name='latest-telemetry'),
]
