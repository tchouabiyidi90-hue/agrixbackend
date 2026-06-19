import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import farms.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrix_backend.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            farms.routing.websocket_urlpatterns
        )
    ),
})
