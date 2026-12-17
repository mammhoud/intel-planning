"""Django admin registration for the events app.

Wagtail's snippet UI (registered on the model) is the primary editor; this
admin gives staff read/write access to registrations, which are not snippets.
"""

from django.contrib import admin

from apps.events.models import (
    Event,
    EventAuditLog,
    EventDailyMetric,
    EventRegistration,
    RegistrationAttendee,
    TicketType,
)


class TicketTypeInline(admin.TabularInline):
    model = TicketType
    extra = 1


class RegistrationAttendeeInline(admin.TabularInline):
    model = RegistrationAttendee
    extra = 0


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "event_type", "start_date", "capacity", "is_free")
    list_filter = ("status", "event_type", "is_online", "is_free")
    search_fields = ("title", "description", "location", "slug")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [TicketTypeInline]


@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ("pk", "event", "user", "status", "quantity", "total", "created_at")
    list_filter = ("status", "payment_provider")
    search_fields = ("event__title", "user__email", "contact_email")
    inlines = [RegistrationAttendeeInline]


@admin.register(TicketType)
class TicketTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "event", "price", "currency", "capacity", "is_active")
    list_filter = ("is_active", "currency")
    search_fields = ("name", "event__title")


admin.site.register(EventAuditLog)
admin.site.register(EventDailyMetric)
