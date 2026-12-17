"""Public member card — ``/people/<username>/``.

The public half of the profile surface (the private tabs stay under
``/profile/settings/<tab>/``).  One URL, two roads: the full document, or only
the card over HTMX so the same markup can be swapped into another page.

Both responses carry the ``Cache-Control`` the visibility tier requires
(``apps.domain.services.profiles.cards.cache_control_for``): public cards are
shared-cacheable for five minutes, members-only cards stay private to the
session, and a private profile is never stored at all.  A private profile
still renders its anonymised shell — a member who hides their details keeps
their name and handle, and nothing else.
"""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.http import Http404
from django.shortcuts import render
from django.views.generic import View

from apps.domain.services.profiles import (
    CACHE_PRIVATE,
    CACHE_PUBLIC,
    card_for_user,
    cache_control_for,
    person_for_user,
)

PAGE_TEMPLATE = "pages/profile_public.html"
CARD_TEMPLATE = "pages/partials/profile_card.html"


def is_htmx(request) -> bool:
    return request.META.get("HTTP_HX_REQUEST") == "true"


class PublicProfileCardView(View):
    """One member card: the document, or just the card over HTMX."""

    def get(self, request, username: str):
        user = (
            get_user_model()
            .objects.filter(username__iexact=username)
            .only("username", "first_name", "last_name", "date_joined")
            .first()
        )
        if user is None:
            raise Http404(f"No account named {username!r}")

        # One Person lookup feeds the card, its cache rule and its indexing
        # rule, so the three can never disagree about who is looking.
        person = person_for_user(user)
        viewer = request.user
        card = card_for_user(user, viewer)
        cache_control = cache_control_for(person, viewer)

        response = render(
            request,
            CARD_TEMPLATE if is_htmx(request) else PAGE_TEMPLATE,
            {"card": card},
        )
        response["Cache-Control"] = cache_control
        # A per-session card must not be collapsed into one cache entry by a
        # proxy that ignores the request's cookies — same reason the private
        # profile tabs vary on Cookie.
        if cache_control != CACHE_PUBLIC:
            response["Vary"] = "Cookie, HX-Request"
        if is_htmx(request):
            response["HX-Push-Url"] = f"/people/{user.username}/"
        # A profile whose detail is not shown to this viewer must not be
        # advertised to search engines, even though its shell is reachable.
        if card.get("visibility") != "public":
            response["X-Robots-Tag"] = "noindex"
        return response