"""Custom Platforms Landing email background tasks.

Uses ``@task`` from ``django_fusion.tasks`` for broker-agnostic enqueue.
Configure in settings.py::

    FUSION_TASKS = {
        "BACKEND": "django_fusion.tasks.backends.dramatiq.DramatiqBackend",
        "BROKER_URL": "redis://localhost:6379/1",
    }
"""

from __future__ import annotations

import logging

from django_fusion.tasks import task

logger = logging.getLogger(__name__)


@task(queue="email", max_retries=5, min_backoff=30_000)
def send_newsletter(campaign_id: int):
    """Send one newsletter campaign to its resolved audience.

    ``campaign_id`` is a ``content.NewsletterCampaign`` primary key. The
    audience (all / active-only / a custom selection) and the template shell
    are resolved by :func:`apps.content.services.newsletter.send_campaign`,
    which also stamps ``sent_date`` / ``total_recipients``.
    """
    from apps.content.models.newsletter import NewsletterCampaign  # noqa: PLC0415
    from apps.content.services.newsletter import send_campaign  # noqa: PLC0415

    campaign = NewsletterCampaign.objects.filter(pk=campaign_id).first()
    if campaign is None:
        logger.warning("Newsletter campaign %d not found.", campaign_id)
        return
    count = send_campaign(campaign)
    logger.info("Newsletter campaign %d sent to %d subscribers.", campaign_id, count)


def send_contact_form_notification_now(contact_id: int):
    """Notify site admins about a new contact-form submission.

    The landing contact form persists ``ContactSubmission`` rows (not
    Wagtail's generic ``FormSubmission`` model), so this task reads that
    product-owned audit record and emails ``settings.ADMINS``.
    """
    from apps.content.models.contact import ContactSubmission  # noqa: PLC0415

    sub = ContactSubmission.objects.filter(id=contact_id).first()

    if sub is None:
        logger.warning("Contact submission %d not found.", contact_id)
        return

    from django.conf import settings
    from django.core.mail import send_mail

    admin_emails = [address for _name, address in settings.ADMINS if "@" in address]
    if not admin_emails:
        logger.warning("No admin recipients configured — skipping contact notification.")
        return

    field_data = sub.submitted_data or {}
    page_title = sub.page_title or "Contact form"

    send_mail(
        subject=f"New submission: {page_title}",
        message=(
            f"A new form submission was received on '{page_title}'.\n\n"
            + "\n".join(
                f"{key}: {value}" for key, value in field_data.items()
            )
            + f"\n\nSubmission: {sub.page_url or '(no URL)'}"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=admin_emails,
        fail_silently=False,
    )


def send_order_confirmation_now(order_id: int):
    """Email the customer a receipt for a captured shop order."""
    from django.conf import settings  # noqa: PLC0415
    from django.core.mail import send_mail  # noqa: PLC0415

    from plugins.ecomm.models import Order  # noqa: PLC0415

    order = (
        Order.objects.filter(pk=order_id)
        .prefetch_related("items__product", "items__course")
        .first()
    )
    if order is None:
        logger.warning("Order %d not found for confirmation email.", order_id)
        return
    if not order.email:
        logger.info("Order %d has no email address; skipping confirmation.", order_id)
        return

    lines = [
        f"{item.quantity} x {item.title} — {item.line_total:.2f}"
        for item in order.items.all()
    ]
    from apps.content.models.settings import catalog_currency  # noqa: PLC0415

    currency = catalog_currency()
    payment_line = (
        "Payment received."
        if order.status == Order.PAID
        else "Payment is pending; we will confirm it separately."
    )
    body = (
        f"Thanks for your order from Custom Platforms.\n\n"
        f"Order #{order.pk}\n"
        f"Status: {order.get_status_display()}\n"
        f"{payment_line}\n\n"
        + ("\n".join(lines) or "(no line items)")
        + f"\n\nTotal: {order.total:.2f} {currency}\n"
        f"Placed: {order.created_at:%Y-%m-%d %H:%M} UTC\n\n"
        "View your receipt in the account order history.\n"
    )
    send_mail(
        subject=f"Order #{order.pk} confirmed — Custom Platforms",
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[order.email],
        fail_silently=False,
    )


@task(queue="email", max_retries=3)
def send_order_confirmation(order_id: int):
    """Queued entry point for :func:`send_order_confirmation_now`."""
    return send_order_confirmation_now(order_id)


@task(queue="email", max_retries=3)
def send_contact_form_notification(contact_id: int):
    """Queued entry point for :func:`send_contact_form_notification_now`."""
    return send_contact_form_notification_now(contact_id)


@task(queue="email", schedule="0 8 * * 1")
def send_weekly_site_stats():
    """Compile and email weekly site analytics to administrators.

    Runs every Monday at 08:00 UTC.  Gathers page views, new subscribers,
    form submissions, and any other relevant metrics from the past 7 days.
    """
    from datetime import timedelta

    from django.conf import settings
    from django.core.mail import send_mail
    from django.utils import timezone

    since = timezone.now() - timedelta(days=7)

    # Gather stats from the Wagtail page tree
    from wagtail.models import Page  # noqa: PLC0415

    new_pages = Page.objects.filter(live=True, first_published_at__gte=since).count()

    # Subscriber growth
    try:
        from apps.content.models.newsletter import NewsletterSubscriber  # noqa: PLC0415
        new_subscribers = NewsletterSubscriber.objects.filter(
            created_at__gte=since
        ).count()
    except ImportError:
        new_subscribers = 0

    # Contact requests — the landing form persists the product-owned
    # ContactSubmission audit row, not Wagtail's generic FormSubmission.
    from apps.content.models.contact import ContactSubmission  # noqa: PLC0415

    new_submissions = ContactSubmission.objects.filter(
        submission_date__gte=since
    ).count()

    body = (
        f"Weekly Site Stats\n"
        f"─────────────────\n"
        f"Period: {since.date()} → {timezone.now().date()}\n\n"
        f"New pages published: {new_pages}\n"
        f"New newsletter subscribers: {new_subscribers}\n"
        f"New form submissions: {new_submissions}\n"
    )

    admin_emails = [address for _name, address in settings.ADMINS if "@" in address]
    if not admin_emails:
        logger.info("No admin recipients configured — skipping weekly stats email.")
        return

    send_mail(
        subject=f"Weekly Stats — {timezone.now().date()}",
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=admin_emails,
        fail_silently=False,
    )


@task(queue="email", schedule="*/5 * * * *")
def send_scheduled_newsletters():
    """Fire every newsletter campaign whose schedule is due.

    The periodic sweep behind DRAFT → IMMEDIATE / SCHEDULED / REUSE campaign
    scheduling (see ``apps.content.services.newsletter.send_due_campaigns``
    and the ``send_scheduled_newsletters`` management command). Runs every
    five minutes; sends are idempotent — a campaign is stamped
    ``sent_date`` on first delivery and never re-sent.
    """
    from apps.content.services.newsletter import send_due_campaigns  # noqa: PLC0415

    result = send_due_campaigns()
    if result["campaigns"]:
        logger.info(
            "Scheduled newsletter sweep sent %d message(s) across %d campaign(s): %s",
            result["sent"],
            len(result["campaigns"]),
            result["campaigns"],
        )
    return result
