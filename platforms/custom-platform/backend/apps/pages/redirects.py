"""Permanent redirect helpers for the courses → webinars rename (W1).

``/courses/`` was the learning catalogue before W1. The catalogue now lives at
``/webinars/``, and every old URL has to keep working: the Django road serves
the real 301 here, the Astro static build has no ``/courses/`` route at all (its
dev server proxies the prefix, and nginx does the same in production).
"""

from __future__ import annotations

from django.http import HttpRequest, HttpResponsePermanentRedirect


def courses_redirect(request: HttpRequest, slug: str | None = None) -> HttpResponsePermanentRedirect:
    """301 ``/courses/…`` to the equivalent ``/webinars/…`` URL.

    ``?lang=``/``?language=`` overrides survive the hop so a language-scoped
    link keeps its target language.
    """
    target = "/webinars/" if not slug else f"/webinars/{slug}/"
    query = request.META.get("QUERY_STRING", "")
    if query:
        target = f"{target}?{query}"
    return HttpResponsePermanentRedirect(target)
