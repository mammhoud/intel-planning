"""ASGI entry point — Django application plus Channels WebSocket routing.

Serves both the existing WSGI-style Django app (HTTP) and the new WebSocket
chat protocol on the same Redis-backed channel layer. No new dependencies:
``channels`` and ``channels_redis`` are already installed; Redis is already
configured as the dramatiq broker.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

#: Django HTTP application (unchanged WSGI behavior through ASGI).
django_application = get_asgi_application()

from channels.auth import AuthMiddlewareStack  # noqa: E402
from channels.routing import ProtocolTypeRouter, URLRouter  # noqa: E402

from apps.chat.routing import websocket_urlpatterns  # noqa: E402

application = ProtocolTypeRouter(
    {
        "http": django_application,
        "websocket": AuthMiddlewareStack(URLRouter(websocket_urlpatterns)),
    }
)
