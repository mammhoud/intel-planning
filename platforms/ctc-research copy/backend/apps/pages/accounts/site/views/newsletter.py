"""Newsletter subscribe endpoint — reconstructed from the accounts route.

``/accounts/newsletter/subscribe/`` accepts an email POST and (un)subscribes
the address via the domain ``Subscriber`` model; the original implementation
is missing from this checkout.
"""

from __future__ import annotations

import logging
import secrets

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.views import View

from apps.domain.models.newsletter.subscriber import Subscriber

logger = logging.getLogger(__name__)


class NewsletterSubscribeView(View):
    """Subscribe the posted email address to the newsletter."""

    def get(self, request: HttpRequest) -> HttpResponse:
        return redirect("/")

    def post(self, request: HttpRequest) -> HttpResponse:
        email = (request.POST.get("email") or "").strip().lower()
        if not email:
            messages.error(request, "Please provide an email address.")
            return redirect(request.META.get("HTTP_REFERER", "/"))

        subscriber, created = Subscriber.objects.get_or_create(
            email=email,
            defaults={
                "source": "accounts:subscribe_newsletter",
                "confirmation_token": secrets.token_urlsafe(32),
                "unsubscribe_token": secrets.token_urlsafe(32),
            },
        )
        if not created and subscriber.status == "unsubscribed":
            subscriber.status = "pending"
            subscriber.save(update_fields=["status", "updated_at"])

        if created:
            messages.success(request, "Almost there — check your inbox to confirm.")
        else:
            messages.info(request, "You're already on the list.")
        return redirect(request.META.get("HTTP_REFERER", "/"))
