from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'^/?ws/farm/(?P<farm_id>\d+)/$', consumers.FarmConsumer.as_asgi()),
]
