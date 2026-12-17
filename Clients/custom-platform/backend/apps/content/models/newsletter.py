"""
Newsletter subscribers — managed as a Wagtail snippet.

Signups flow through ``POST /api/newsletter/subscribe/`` (see
``apps/pages/api.py``) which upserts rows here and fires the post-subscribe
side effects (branded welcome email + provider sync — see
``apps/content/services/newsletter.py``). The snippet list in the Wagtail
admin shows every subscriber with status, source and sync state so the team
can review, export (CSV), broadcast an email to everyone, or pause signups.
"""

from __future__ import annotations

from pathlib import Path

from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.functional import cached_property
from django.utils.translation import gettext_lazy as _
from wagtail import blocks
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.admin.ui.tables import BooleanColumn, Column, DateColumn
from wagtail.admin.widgets.button import HeaderButton
from wagtail.fields import StreamField
from wagtail.models import DraftStateMixin, PreviewableMixin, RevisionMixin
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import IndexView, SnippetViewSet

from apps.content.blocks import ButtonBlock


class NewsletterSubscriber(models.Model):
    """A single email subscribed to the Custom Platforms newsletter."""

    email = models.EmailField(
        _("email"), unique=True, db_index=True,
        help_text=_("Subscribed email address (unique)."),
    )
    is_active = models.BooleanField(
        _("active"), default=True, db_index=True,
        help_text=_("Uncheck to pause this subscription (unsubscribe)."),
    )
    source = models.CharField(
        _("source"), max_length=40, blank=True, default="footer",
        choices=[
            ("footer", _("Footer signup")),
            ("contact", _("Contact form")),
            ("product", _("Product page")),
            ("other", _("Other")),
        ],
        help_text=_("Where this address subscribed from."),
    )
    welcome_sent_at = models.DateTimeField(
        _("welcome email sent"), null=True, blank=True, editable=False,
        help_text=_("When the branded welcome email was last sent. Unset if "
                    "the send failed or this address was imported."),
    )
    provider_synced_at = models.DateTimeField(
        _("provider synced"), null=True, blank=True, editable=False,
        help_text=_("When the row was last pushed to the configured email "
                    "provider (Mailchimp / Brevo / webhook). Unset when no "
                    "provider is configured or the sync failed."),
    )
    created_at = models.DateTimeField(_("created at"), default=timezone.now)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    panels = [
        MultiFieldPanel([
            FieldPanel("email"),
            FieldPanel("is_active"),
            FieldPanel("source"),
        ], heading=_("Subscriber")),
        MultiFieldPanel([
            FieldPanel("welcome_sent_at", read_only=True),
            FieldPanel("provider_synced_at", read_only=True),
            FieldPanel("created_at", read_only=True),
            FieldPanel("updated_at", read_only=True),
        ], heading=_("Delivery state")),
    ]

    class Meta:
        app_label = "content"
        verbose_name = _("newsletter subscriber")
        verbose_name_plural = _("newsletter subscribers")
        ordering = ["-created_at"]

    def __str__(self):
        status = "active" if self.is_active else "paused"
        return f"{self.email} ({status})"


class NewsletterSubscriberIndexView(IndexView):
    """Snippet index with an ``Email subscribers`` action in the header.

    Opens the broadcast page (/admin/newsletter/broadcast/) — a Wagtail
    admin view that batch-emails every active subscriber through the branded
    newsletter shell.
    """

    @cached_property
    def header_buttons(self):
        buttons = super().header_buttons
        buttons.append(HeaderButton(
            _("Email subscribers"),
            url=reverse("wagtailadmin_newsletter_broadcast"),
            icon_name="mail",
        ))
        return buttons


class NewsletterSubscriberViewSet(SnippetViewSet):
    """Wagtail snippet viewset — the admin home for the subscriber list.

    Converts the model from a bare ``@register_snippet`` into a full viewset:
    list columns, filters, search, the built-in CSV export (the team can pull
    a Mailchimp/Brevo-ready file without leaving the admin), and the header
    broadcast action.
    """

    model = NewsletterSubscriber
    menu_label = _("Newsletter subscribers")
    icon = "mail"
    add_to_admin_menu = True

    list_display = [
        Column("email", label=_("Email")),
        BooleanColumn("is_active", label=_("Active")),
        Column("source", label=_("Source")),
        DateColumn("created_at", label=_("Signed up"), sort_key="created_at"),
        DateColumn("welcome_sent_at", label=_("Welcome sent"), sort_key="welcome_sent_at"),
        DateColumn("provider_synced_at", label=_("Provider synced"), sort_key="provider_synced_at"),
    ]
    list_filter = ["is_active", "source"]
    search_fields = ["email"]
    index_view_class = NewsletterSubscriberIndexView

    # Built-in CSV export (list view → Export) — the same row set the
    # provider sync management command pushes via the API.
    list_export = [
        "email", "is_active", "source", "welcome_sent_at", "provider_synced_at", "created_at",
    ]
    export_headings = {
        "email": _("Email"),
        "is_active": _("Active"),
        "source": _("Source"),
        "welcome_sent_at": _("Welcome sent"),
        "provider_synced_at": _("Provider synced"),
        "created_at": _("Signed up"),
    }


register_snippet(NewsletterSubscriberViewSet)


# ═══════════════════════════════════════════════════════════════════
# Newsletter templates (Wagtail-managed email shells)
# ═══════════════════════════════════════════════════════════════════

#: Email shells that are NOT campaign templates (welcome/broadcast one-offs).
_RESERVED_TEMPLATES = {
    "welcome_message.html",
    "welcome_message.txt",
    "welcome_subject.txt",
    "broadcast_message.html",
    "broadcast_message.txt",
}


def _email_template_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "templates" / "newsletter" / "email"


def campaign_template_choices() -> list[tuple[str, str]]:
    """Selectable campaign shells, discovered from the email template dir.

    Returns ``[(template_name, label), ...]`` so an editor picks the shipped
    shell in Wagtail instead of typing a path. Scans at call time (Django
    accepts a callable for ``choices``) so a newly added template appears
    without a code change.
    """
    base = _email_template_dir()
    choices: list[tuple[str, str]] = []
    if not base.is_dir():
        return choices
    for path in sorted(base.glob("campaign*.html")):
        if path.name in _RESERVED_TEMPLATES:
            continue
        label = path.stem.removeprefix("campaign").strip("_-").replace("_", " ").title()
        choices.append((f"newsletter/email/{path.name}", label or "Default campaign"))
    return choices


class NewsletterTemplate(models.Model):
    """A reusable campaign shell + subject pattern, edited in Wagtail.

    The template owns the *envelope* (subject line pattern, HTML shell, plain
    fallback); the campaign owns the *content* (body StreamField, CTA). Editors
    can add a shell file under ``templates/newsletter/email/campaign_*.html`` and
    it becomes selectable here without a migration.
    """

    name = models.CharField(_("name"), max_length=100)
    slug = models.SlugField(_("slug"), unique=True, max_length=120)
    description = models.CharField(_("description"), max_length=255, blank=True, default="")
    subject = models.CharField(
        _("subject pattern"), max_length=200, default="{{ site_name }} · {{ campaign_title }}",
        help_text=_("Django template — {{ site_name }} and {{ campaign_title }} are available."),
    )
    html_template = models.CharField(
        _("HTML template"), max_length=200, blank=True, default="",
        choices=campaign_template_choices,
        help_text=_("Shell rendering the campaign body."),
    )
    text_template = models.CharField(
        _("plain-text template"), max_length=200, blank=True, default="",
        help_text=_("Optional plain-text fallback; defaults to the shared campaign text shell."),
    )
    from_email = models.EmailField(
        _("from email"), blank=True, default="",
        help_text=_("Overrides the site default sender for this template."),
    )
    is_default = models.BooleanField(_("default"), default=False, db_index=True)
    is_active = models.BooleanField(_("active"), default=True, db_index=True)
    sort_order = models.IntegerField(_("sort order"), default=0)

    panels = [
        MultiFieldPanel(
            [FieldPanel("name"), FieldPanel("slug"), FieldPanel("description")],
            heading=_("Template"),
        ),
        MultiFieldPanel(
            [FieldPanel("subject"), FieldPanel("html_template"), FieldPanel("text_template")],
            heading=_("Rendering"),
        ),
        MultiFieldPanel(
            [FieldPanel("from_email"), FieldPanel("is_default"), FieldPanel("is_active"),
             FieldPanel("sort_order")],
            heading=_("Delivery"),
        ),
    ]

    class Meta:
        app_label = "content"
        ordering = ["sort_order", "name"]
        verbose_name = _("newsletter template")
        verbose_name_plural = _("newsletter templates")

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        # Keep exactly one default: saving a new default clears the others.
        super().save(*args, **kwargs)
        if self.is_default:
            type(self).objects.exclude(pk=self.pk).filter(is_default=True).update(is_default=False)

    @classmethod
    def default(cls):
        return (
            cls.objects.filter(is_default=True, is_active=True).first()
            or cls.objects.filter(is_active=True).order_by("sort_order", "name").first()
        )


class NewsletterTemplateViewSet(SnippetViewSet):
    model = NewsletterTemplate
    menu_label = _("Newsletter templates")
    icon = "doc-full"
    add_to_admin_menu = True
    menu_order = 240
    list_display = ["name", "slug", BooleanColumn("is_default"), BooleanColumn("is_active"), "sort_order"]
    list_filter = ["is_default", "is_active"]
    search_fields = ["name", "slug", "subject"]


register_snippet(NewsletterTemplateViewSet)


# ═══════════════════════════════════════════════════════════════════
# Newsletter campaigns (author → preview → send now / schedule / reuse)
# ═══════════════════════════════════════════════════════════════════

class NewsletterCampaign(DraftStateMixin, RevisionMixin, PreviewableMixin, models.Model):
    """A Wagtail-authored newsletter with scheduling and audience control.

    Delivery modes (``schedule_type``):

    * ``DRAFT``      — author only, never auto-sent.
    * ``IMMEDIATE``  — sent the moment it is published / the action is run.
    * ``SCHEDULED``  — sent by ``send_scheduled_newsletters`` once
      ``scheduled_date`` has passed.
    * ``REUSE``      — reuses another campaign's schedule (``reuse_from``), so a
      recurring cadence is authored once and pointed at.

    Audience (``audience_type``): every subscriber, active-only, or a custom
    selection of ``recipients`` picked in the admin.
    """

    DRAFT = "DRAFT"
    IMMEDIATE = "IMMEDIATE"
    SCHEDULED = "SCHEDULED"
    REUSE = "REUSE"
    SCHEDULE_CHOICES = [
        (DRAFT, _("Save as draft")),
        (IMMEDIATE, _("Send immediately")),
        (SCHEDULED, _("Custom schedule")),
        (REUSE, _("Reuse an existing schedule")),
    ]

    ALL = "ALL"
    ACTIVE = "ACTIVE"
    SPECIFIC = "SPECIFIC"
    AUDIENCE_CHOICES = [
        (ALL, _("All subscribers")),
        (ACTIVE, _("Active subscribers only")),
        (SPECIFIC, _("Specific subscribers")),
    ]

    title = models.CharField(_("title"), max_length=200)
    subject = models.CharField(
        _("subject"), max_length=200, blank=True, default="",
        help_text=_("Overrides the template subject pattern when set."),
    )
    preview_text = models.CharField(_("preview text"), max_length=300, blank=True, default="")
    header_image = models.ForeignKey(
        "wagtailimages.Image", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="+", verbose_name=_("header image"),
    )
    body = StreamField(
        [
            ("heading", blocks.CharBlock(form_classname="title", label=_("Heading"))),
            ("paragraph", blocks.RichTextBlock(label=_("Paragraph"))),
            ("button", ButtonBlock()),
        ],
        use_json_field=True, blank=True, verbose_name=_("content"),
    )
    template = models.ForeignKey(
        NewsletterTemplate, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="campaigns", verbose_name=_("template"),
        help_text=_("Falls back to the default template when empty."),
    )

    schedule_type = models.CharField(
        _("schedule"), max_length=15, choices=SCHEDULE_CHOICES, default=DRAFT, db_index=True,
    )
    scheduled_date = models.DateTimeField(_("scheduled date"), null=True, blank=True)
    reuse_from = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="reused_by", verbose_name=_("reuse schedule from"),
        help_text=_("Copies this campaign's schedule when schedule = Reuse."),
    )

    audience_type = models.CharField(
        _("audience"), max_length=10, choices=AUDIENCE_CHOICES, default=ACTIVE, db_index=True,
    )
    recipients = models.ManyToManyField(
        NewsletterSubscriber, blank=True, related_name="campaigns",
        verbose_name=_("recipients"),
        help_text=_("Used when audience = Specific subscribers."),
    )

    sent_date = models.DateTimeField(_("sent"), null=True, blank=True, editable=False, db_index=True)
    total_recipients = models.PositiveIntegerField(_("recipients reached"), default=0, editable=False)
    sent_by = models.ForeignKey(
        "auth.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="sent_campaigns", editable=False, verbose_name=_("sent by"),
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    revisions = GenericRelation(
        "wagtailcore.Revision",
        content_type_field="base_content_type",
        object_id_field="object_id",
        related_query_name="newsletter_campaign",
        for_concrete_model=False,
    )

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("title"),
                FieldPanel("subject"),
                FieldPanel("preview_text"),
                FieldPanel("header_image"),
                FieldPanel("body"),
                FieldPanel("template"),
            ],
            heading=_("Content"),
        ),
        MultiFieldPanel(
            [FieldPanel("schedule_type"), FieldPanel("scheduled_date"), FieldPanel("reuse_from")],
            heading=_("Schedule"),
        ),
        MultiFieldPanel(
            [FieldPanel("audience_type"), FieldPanel("recipients")],
            heading=_("Audience"),
        ),
    ]

    class Meta:
        app_label = "content"
        ordering = ["-created_at"]
        verbose_name = _("newsletter campaign")
        verbose_name_plural = _("newsletter campaigns")

    def __str__(self) -> str:
        return self.title

    # ── schedule resolution ────────────────────────────────────────────

    def resolve_scheduled_at(self):
        """The effective send time, or ``None`` for draft/immediate."""
        if self.schedule_type == self.SCHEDULED:
            return self.scheduled_date
        if self.schedule_type == self.REUSE and self.reuse_from_id:
            return self.reuse_from.resolve_scheduled_at()
        return None

    @property
    def is_sent(self) -> bool:
        return bool(self.sent_date)

    @property
    def status(self) -> str:
        if self.sent_date:
            return _("Sent")
        if self.schedule_type == self.SCHEDULED and self.scheduled_date:
            return _("Scheduled") if self.scheduled_date > timezone.now() else _("Due")
        if self.schedule_type == self.REUSE and self.reuse_from_id:
            return _("Reusing schedule")
        if self.schedule_type == self.IMMEDIATE:
            return _("Ready to send")
        return _("Draft")

    # ── preview ────────────────────────────────────────────────────────

    def get_preview_template(self, request, mode_name: str = "") -> str:
        return "newsletter/email/campaign.html"

    def get_preview_context(self, request, mode_name: str = "") -> dict:
        from apps.content.services.newsletter import campaign_render_context

        return campaign_render_context(self, email="preview@custom-platform")


class NewsletterCampaignViewSet(SnippetViewSet):
    """Admin home for campaigns — author, preview, then send now / schedule."""

    model = NewsletterCampaign
    menu_label = _("Newsletter campaigns")
    icon = "mail"
    add_to_admin_menu = True
    menu_order = 235

    list_display = ["title", "schedule_type", "audience_type", "status", "sent_date"]
    list_filter = ["schedule_type", "audience_type", "sent_date"]
    search_fields = ["title", "subject", "preview_text"]

    list_actions = ["send_now_action", "send_test_action"]

    def send_now_action(self, request, queryset):
        """Send every selected campaign immediately (ignores its schedule)."""
        from django.contrib import messages

        from apps.content.services.newsletter import send_campaign

        sent = 0
        for campaign in queryset:
            sent += send_campaign(campaign, user=request.user, force_now=True)
        messages.success(
            request,
            _("Sent %(count)d campaign message(s).") % {"count": sent},
        )

    send_now_action.label = _("Send now")
    send_now_action.icon = "mail"

    def send_test_action(self, request, queryset):
        """Email the campaign to the requesting user only."""
        from django.contrib import messages

        from apps.content.services.newsletter import send_campaign_test

        address = getattr(request.user, "email", "")
        if not address:
            messages.error(request, _("Your account has no email address."))
            return
        sent = sum(send_campaign_test(campaign, [address]) for campaign in queryset)
        messages.success(
            request,
            _("Sent %(count)d test email(s) to %(email)s.")
            % {"count": sent, "email": address},
        )

    send_test_action.label = _("Send test email")
    send_test_action.icon = "view"


register_snippet(NewsletterCampaignViewSet)
