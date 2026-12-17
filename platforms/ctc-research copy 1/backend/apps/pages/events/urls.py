"""Event registration API routes.

Mounted from ``apps/urls.py`` under ``apis/events/`` — outside
``i18n_patterns`` (language-neutral API) and before the Wagtail catch-all.
"""

from django.urls import path

from .views.api import (
    event_analytics_view,
    event_checkout_view,
    event_detail_view,
    events_list_view,
    organizer_event_action_view,
    organizer_events_view,
    organizer_registration_refund_view,
    organizer_registrations_export_view,
    organizer_registrations_view,
    organizer_ticket_detail_view,
    organizer_tickets_view,
    registration_cancel_view,
    registration_check_in_view,
    registration_refund_view,
    registrations_list_view,
)

app_name = "events_api"

urlpatterns = [
    # Collection routes first: ``<slug:slug>/`` patterns below must never
    # swallow ``organizer/`` or ``registrations/``.
    path("", events_list_view, name="event-list"),
    path("organizer/", organizer_events_view, name="organizer-events"),
    # Organizer lifecycle actions and analytics on a specific event.
    path(
        "organizer/<slug:slug>/analytics/",
        event_analytics_view,
        name="event-analytics",
    ),
    # Ticket tiers and the attendee sheet live under the same owned event.
    path(
        "organizer/<slug:slug>/tickets/",
        organizer_tickets_view,
        name="organizer-tickets",
    ),
    path(
        "organizer/<slug:slug>/tickets/<int:pk>/",
        organizer_ticket_detail_view,
        name="organizer-ticket-detail",
    ),
    path(
        "organizer/<slug:slug>/registrations/export/",
        organizer_registrations_export_view,
        name="organizer-registrations-export",
    ),
    path(
        "organizer/<slug:slug>/registrations/<int:pk>/refund/",
        organizer_registration_refund_view,
        name="organizer-registration-refund",
    ),
    path(
        "organizer/<slug:slug>/registrations/",
        organizer_registrations_view,
        name="organizer-registrations",
    ),
    path(
        "organizer/<slug:slug>/",
        organizer_event_action_view,
        name="organizer-event-action",
    ),
    # Detail before checkout so ``<slug>/checkout/`` never shadows it
    # (both are distinct literal patterns; order is readability only).
    path("<slug:slug>/detail/", event_detail_view, name="event-detail"),
    path("<slug:slug>/checkout/", event_checkout_view, name="event-checkout"),
    path("registrations/", registrations_list_view, name="registrations"),
    path(
        "registrations/<int:pk>/check-in/",
        registration_check_in_view,
        name="registration-check-in",
    ),
    path(
        "registrations/<int:pk>/cancel/",
        registration_cancel_view,
        name="registration-cancel",
    ),
    path(
        "registrations/<int:pk>/refund/",
        registration_refund_view,
        name="registration-refund",
    ),
]
