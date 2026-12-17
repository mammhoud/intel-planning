"""Core course views — reconstructed export surface.

``apps.core.views`` re-exports seven legacy course view names. The
enrollment/wishlist helpers are the consolidated implementations from
``apps.learning.views.courses``; the four page functions (catalog/search/
filter/detail) have no surviving implementation and delegate to the
consolidated front course detail view where possible. Nothing outside this
package currently references the four page functions.
"""

from __future__ import annotations

from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect

from apps.learning.views.courses import (
    FrontCourseDetailView,
    course_enrollment_create as course_enrollment_create,  # noqa: F401
    course_enrollment_form as course_enrollment_form,  # noqa: F401
    course_wishlist_toggle as course_wishlist_toggle,  # noqa: F401
)


def course_catalog(request: HttpRequest) -> HttpResponse:
    """Legacy course catalog page — redirects to the front course list."""
    return redirect("/courses/")


def course_search(request: HttpRequest) -> HttpResponse:
    """Legacy course search page — served by the front course detail view."""
    return FrontCourseDetailView.as_view()(request)


def course_filter(request: HttpRequest) -> HttpResponse:
    """Legacy course filter page — served by the front course detail view."""
    return FrontCourseDetailView.as_view()(request)


def course_detail(request: HttpRequest, slug: str) -> HttpResponse:
    """Legacy course detail page — delegates to the consolidated view."""
    return FrontCourseDetailView.as_view()(request, slug=slug)


__all__ = [
    "course_catalog",
    "course_search",
    "course_filter",
    "course_detail",
    "course_enrollment_form",
    "course_enrollment_create",
    "course_wishlist_toggle",
]
