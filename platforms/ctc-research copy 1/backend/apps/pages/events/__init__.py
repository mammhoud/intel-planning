"""Events app — event registrations, tickets, and checkout.

Owns the registration side of the events domain:

- ``models``    — ``TicketType``, ``EventRegistration``, ``RegistrationAttendee``
- ``services``  — capacity/waitlist/price rules and confirmation
- ``api``       — ``/apis/events/...`` detail, checkout, my-registrations
- Wagtail admin — registration list/export and ticket management

The event *content* itself stays in ``handlers.Event`` (the snippet
``EventPage`` lists); this app only adds the registrable layer on top.
"""
