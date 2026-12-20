"""WebSocket URL patterns for the chat app (P1: WebSocket upgrade).

Routes:
  ws/chat/<conversation_pk>/  — join a conversation's real-time message stream.
"""

from django.urls import re_path

from . import consumers

websocket_urlpatterns = [
    re_path(r"ws/chat/(?P<pk>\d+)/$", consumers.ChatConsumer.as_asgi()),
]
