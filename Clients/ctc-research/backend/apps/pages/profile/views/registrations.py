"""Profile — my event registrations (upcoming, past, cancel)."""

import logging

from django.http import HttpRequest, JsonResponse
from django.utils.translation import gettext as _
from django_fusion.routes.http.notifications import NotificationMixin
from django_fusion.routes.pages.handler import PageHandler

from apps.pages.events.models import EventRegistration
from apps.pages.events.services import cancel as cancel_registration
from apps.pages.events.services import registrations_for

logger = logging.getLogger(__name__)


class RegistrationsView(PageHandler, NotificationMixin):
    """The participant's own event registrations.

    Only ever lists ``request.user``'s rows — there is no way to pass another
    user id in, so the own-registrations-only rule cannot be bypassed here.
    """

    page_title = "My Registrations"
    template_name = "base_profile.html"
    fragment_name = "profile.registrations"
    layout_path = "profile/skeleton.html"

    def get_context_data(self, request: HttpRequest, **kwargs):
        self.request = request
        context = super().get_context_data(**kwargs)
        if request.user.is_authenticated:
            upcoming, past = registrations_for(request.user)
            context.update(
                {
                    "upcoming_registrations": upcoming,
                    "past_registrations": past,
                    "registrations_count": len(upcoming) + len(past),
                }
            )
        return context

    def process_post(self, request: HttpRequest, *args, **kwargs):
        """Cancel a registration the signed-in user owns (panel action)."""
        if not request.user.is_authenticated:
            return JsonResponse(
                {"status": "error", "message": _("Authentication required.")}, status=401
            )

        registration_id = request.POST.get("registration_id") or (
            request.GET.get("registration_id")
        )
        if not registration_id:
            return JsonResponse(
                {"status": "error", "message": _("Registration not specified.")},
                status=400,
            )

        registration = EventRegistration.objects.filter(
            pk=registration_id, user=request.user
        ).first()
        if registration is None:
            return JsonResponse(
                {"status": "error", "message": _("Registration not found.")}, status=404
            )

        if registration.status in {"cancelled", "refunded"}:
            return JsonResponse(
                {"status": "success", "registration_id": registration.pk}
            )

        cancel_registration(registration, reason="Cancelled from profile.")
        self.show_notification(
            message=_("Registration cancelled."),
            level="success",
            title=_("Cancelled"),
            duration=3000,
            request=request,
        )
        return JsonResponse({"status": "success", "registration_id": registration.pk})


__all__ = ["RegistrationsView"]
