"""Event registration API routes.

Mounted from ``backend/urls.py`` under ``apis/events/`` — outside
``i18n_patterns`` (language-neutral API) and before the Wagtail catch-all.
"""

from django.urls import path

from .views.api import (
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
    # Collection routes first: ``<uuid:pk>/`` patterns below must never
    # swallow ``organizer/`` or ``registrations/``.
    path("", events_list_view, name="event-list"),
    path("payment-config/", payment_config_view, name="payment-config"),
    path("organizer/", organizer_events_view, name="organizer-events"),
    path("organizer/<uuid:pk>/analytics/", event_analytics_view, name="organizer-analytics"),
    path("organizer/<uuid:pk>/tickets/", organizer_tickets_view, name="organizer-tickets"),
    path("organizer/<uuid:pk>/tickets/<int:ticket_pk>/", organizer_ticket_detail_view, name="organizer-ticket-detail"),
    path("organizer/<uuid:pk>/registrations/", organizer_registrations_view, name="organizer-registrations"),
    path("organizer/<uuid:pk>/registrations/export/", organizer_registrations_export_view, name="organizer-registrations-export"),
    path("organizer/<uuid:pk>/", organizer_event_action_view, name="organizer-event-action"),
    path("registrations/", registrations_list_view, name="registrations-list"),
    path("registrations/<int:pk>/cancel/", registration_cancel_view, name="registration-cancel"),
    path("registrations/<int:pk>/refund/", registration_refund_view, name="registration-refund"),
    path("registrations/<int:pk>/check-in/", registration_check_in_view, name="registration-check-in"),
    # Detail routes last
    path("<uuid:pk>/detail/", event_detail_view, name="event-detail"),
    path("<uuid:pk>/checkout/", event_checkout_view, name="event-checkout"),
    path("<uuid:pk>/payment/confirm/", event_payment_confirm_view, name="event-payment-confirm"),
]
