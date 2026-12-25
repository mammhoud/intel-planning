"""WebSocket consumer for real-time chat (P1: WebSocket upgrade).

Participants connect to ``ws/chat/<conversation_pk>/`` and join a per-conversation
channel group. When a participant sends a message over the WebSocket, the
consumer persists it via ``services.post_message`` and broadcasts the rendered
message fragment to every member of the group, so all open tabs receive new
messages instantly instead of waiting for the HTMX poll interval.

The consumer intentionally keeps the existing HTTP views intact — the
conversation page still loads server-side (HTMX), and the WebSocket is an
additive real-time channel. When the WebSocket path is unavailable (e.g. no
Daphne/ASGI server in a deployment), the page degrades to the existing
cursor-based polling (PL-140) unchanged.
"""

from __future__ import annotations

import asyncio
import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from . import services
from .models import Conversation


class ChatConsumer(AsyncJsonWebsocketConsumer):
    """WebSocket consumer for a single conversation.

    Scope ``url_route.kwargs["pk"]`` is the Conversation primary key.
    ``scope["user"]`` is populated by ``AuthMiddlewareStack`` in ``asgi.py``.
    """

    async def connect(self):
        self.pk = int(self.scope["url_route"]["kwargs"]["pk"])
        self.group_name = f"chat_{self.pk}"

        self.conversation = await database_sync_to_async(
            self._get_conversation_or_none
        )()
        if self.conversation is None:
            await self.close(code=4404)
            return

        user = self.scope["user"]
        if user is None or not user.is_authenticated:
            await self.close(code=4401)
            return

        can_access = await database_sync_to_async(services.can_access)(
            user, self.conversation
        )
        if not can_access:
            await self.close(code=4403)
            return

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(
                self.group_name, self.channel_name
            )

    async def receive_json(self, content, **kwargs):
        """Handle a JSON message from the client.

        Supported ``type`` values:
          * ``chat.message`` — send a new message (``body`` field).
          * ``chat.read`` — mark the conversation as read by the user.
        """
        message_type = content.get("type")

        if message_type == "chat.message":
            await self._handle_send_message(content)
        elif message_type == "chat.read":
            await self._handle_mark_read(content)
        else:
            await self.send_json(
                {"type": "chat.error", "error": f"Unknown message type: {message_type}"}
            )

    # ── Handlers ──────────────────────────────────────────────────────────

    async def _handle_send_message(self, content):
        body = (content.get("body") or "").strip()
        user = self.scope["user"]
        if not body:
            await self.send_json(
                {"type": "chat.error", "error": "Message cannot be empty."}
            )
            return

        message = await database_sync_to_async(services.post_message)(
            self.conversation, user, body
        )

        payload = await database_sync_to_async(self._message_payload)(message)

        # Broadcast to everyone in the conversation group (including sender,
        # whose client can echo-optimistically but the server confirms here).
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "chat.message",
                "message": payload,
            },
        )

        # Offline-participant notification must never block chat delivery —
        # fire it and forget it (inline when no broker is available).
        # thread_sensitive=False avoids sharing database_sync_to_async's
        # single dedicated thread, which deadlocked here under the consumer's
        # event loop.
        from asgiref.sync import sync_to_async
        from .notifications import queue_message_notifications

        asyncio.create_task(
            sync_to_async(queue_message_notifications, thread_sensitive=False)(
                message.pk
            )
        )

    async def _handle_mark_read(self, content):
        user = self.scope["user"]
        await database_sync_to_async(services.mark_read)(self.conversation, user)
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "chat.read",
                "user_id": user.pk,
            },
        )

    # ── Channel group message handlers (inbound broadcasts) ───────────────

    async def chat_message(self, event):
        """Forward a broadcast message to this WebSocket client."""
        await self.send_json(event["message"])

    async def chat_read(self, event):
        """Forward a read-receipt broadcast to this WebSocket client."""
        await self.send_json(event)

    # ── Helpers ───────────────────────────────────────────────────────────

    def _get_conversation_or_none(self):
        from django.shortcuts import get_object_or_404

        try:
            return Conversation.objects.select_related("course", "workspace").get(
                pk=self.pk
            )
        except Conversation.DoesNotExist:
            return None

    def _message_payload(self, message) -> dict:
        """Serialize a ChatMessage into a JSON-friendly dict."""
        return {
            "type": "chat.message",
            "id": message.pk,
            "body": message.body,
            "sender_id": message.sender_id,
            "sender_name": message.sender.get_full_name()
            or message.sender.email
            or message.sender.username,
            "created_at": message.created_at.isoformat(),
            "attachments": [
                {
                    "id": attachment.pk,
                    "url": attachment.file.url,
                    "original_name": attachment.original_name,
                    "is_image": attachment.is_image,
                }
                for attachment in message.attachments.all()
            ],
        }
