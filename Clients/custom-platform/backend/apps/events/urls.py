"""Event API routes — mounted at ``apis/events/`` from the root URLconf."""

from django.urls import path

from .api import (
    event_analytics_view,
    event_checkout_view,
    event_detail_view,
    event_payment_confirm_view,
    events_list_view,
    organizer_event_action_view,
    organizer_events_view,
    organizer_registrations_export_view,
    organizer_registrations_view,
    organizer_ticket_detail_view,
    organizer_tickets_view,
    payment_config_view,
    registration_cancel_view,
    registration_check_in_view,
    registration_refund_view,
    registrations_list_view,
)

app_name = "events_api"

urlpatterns = [
    # Collection routes first — the ``<slug>`` patterns below must never
    # swallow ``organizer/`` or ``registrations/``.
    path("", events_list_view, name="event-list"),
    path("payment-config/", payment_config_view, name="payment-config"),
    path("organizer/", organizer_events_view, name="organizer-events"),
    path("organizer/<slug:slug>/analytics/", event_analytics_view, name="event-analytics"),
    path("organizer/<slug:slug>/tickets/", organizer_tickets_view, name="organizer-tickets"),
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
        "organizer/<slug:slug>/registrations/",
        organizer_registrations_view,
        name="organizer-registrations",
    ),
    path("organizer/<slug:slug>/", organizer_event_action_view, name="organizer-event-action"),
    # Detail before checkout (distinct literals; order is readability only).
    path("<slug:slug>/detail/", event_detail_view, name="event-detail"),
    path("<slug:slug>/checkout/", event_checkout_view, name="event-checkout"),
    path("<slug:slug>/payment/confirm/", event_payment_confirm_view, name="event-payment-confirm"),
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
