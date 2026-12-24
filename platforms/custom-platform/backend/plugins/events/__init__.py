"""Events plugin — registration layer for Event content models.

This plugin provides the ticketing and registration infrastructure:
- TicketType: priced, optionally capacity-limited ticket tiers
- EventRegistration: one person's registration for one event
- RegistrationAttendee: named attendee per seat (badges, dietary, check-in)
- EventAuditLog: immutable audit trail for lifecycle changes
- EventDailyMetric: daily conversion funnel metrics per event

The Event content model lives in apps.domain.handlers.models.manage_event
and is referenced by ForeignKey from the registration models.
"""
