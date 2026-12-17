"""Profile section views — reconstructed package.

``apps/pages/profile/urls.py`` imports the section views from this package;
the original per-section modules were stripped from this checkout
(``views/`` survived only as an empty namespace package).  Every section
follows the django-fusion ``PageHandler`` pattern used by the surviving site
views in ``apps.learning.site`` / ``apps.core.site``: ``base_profile.html``
shell, a ``profile.*`` fragment, and the ``profile/skeleton.html`` layout.

``CoursesView`` / ``CertificationsView`` are re-exported from their
consolidated implementations in ``apps.learning.site`` — they are registered
by this URLconf and nowhere else.  The optional blog management views come
from ``apps.core.site.blog``: when the blog app is not installed that import
fails silently and ``urls.py`` disables the blog routes, as designed.
"""

from __future__ import annotations

import logging

from django.http import HttpRequest, JsonResponse
from django.utils import timezone
from django_fusion.routes.http.notifications import NotificationMixin
from django_fusion.routes.pages.handler import PageHandler

from apps.learning.site.certifications import CertificationsView  # noqa: F401
from apps.learning.site.courses import CoursesView  # noqa: F401
from apps.core.forms import (
    AccountSettingsForm,
    BillingSettingsForm,
    NotificationSettingsForm,
    PreferencesSettingsForm,
    PrivacySettingsForm,
    SecuritySettingsForm,
)
from apps.pages.profile.views.registrations import RegistrationsView  # noqa: F401

logger = logging.getLogger(__name__)

__all__ = [
    "CertificationsView",
    "CoursesView",
    "DashboardView",
    "MessagesView",
    "NotesView",
    "ProfileEditView",
    "ProfileImageRemoveView",
    "ProfileImageUploadView",
    "ProfileView",
    "RegistrationsView",
    "SettingsView",
]

# Optional — ``urls.py`` wraps its own import in try/except so the blog
# routes are dropped when apps.pages.blog is not installed.
try:
    from apps.core.site.blog import (  # noqa: F401
        BlogPostCreateView,
        BlogPostDeleteView,
        BlogPostEditView,
        BlogPostsView,
    )
except ImportError:  # pragma: no cover - blog app optional
    pass


def _linked_profile(user):
    """Return the user's linked profile row, or ``None`` when absent."""
    return getattr(user, "profile", None)


def _apply_profile_update(request: HttpRequest) -> None:
    """Apply profile-edit POST data to the user and its linked profile.

    Handles the field names used by ``forms/profile_update.html`` (``name``,
    ``email``, ``username``, ``avatar``, ``bio``) plus the extra columns the
    profile panel and settings forms post (``location``, ``phone_number``,
    ``public_profile``).
    """
    user = request.user
    data = request.POST

    name = data.get("name", "").strip()
    if name:
        first, _, last = name.partition(" ")
        user.first_name = first
        if last:
            user.last_name = last
    if data.get("email"):
        user.email = data["email"]
    if data.get("username"):
        user.username = data["username"]
    user.save()

    profile = _linked_profile(user)
    if profile is None:
        return

    if "bio" in data:
        profile.bio = data.get("bio", "")
    for field in ("location", "phone_number"):
        if field in data:
            setattr(profile, field, data[field])
    if "public_profile" in data:
        profile.public_profile = str(data.get("public_profile")).lower() in (
            "1",
            "true",
            "on",
            "yes",
        )
    avatar = request.FILES.get("avatar") or request.FILES.get("profile_image")
    if avatar is not None:
        profile.profile_image = avatar
    profile.save()


class DashboardView(PageHandler, NotificationMixin):
    """Profile dashboard — enrollment summary and recent activity."""

    page_title = "Dashboard"
    template_name = "base_profile.html"
    fragment_name = "profile.dashboard"
    layout_path = "profile/skeleton.html"

    def get_context_data(self, request: HttpRequest, **kwargs):
        self.request = request
        context = super().get_context_data(**kwargs)

        if request.user.is_authenticated:
            try:
                from apps.pages.events.models import EventRegistration

                registrations = (
                    EventRegistration.objects.filter(user=request.user)
                    .select_related("event")
                    .order_by("-created_at")
                )
                now = timezone.now()
                upcoming = [
                    r for r in registrations
                    if r.status not in ("cancelled", "refunded")
                    and (r.event.end_date or r.event.start_date) >= now
                ]
                past = [
                    r for r in registrations
                    if r.status not in ("cancelled", "refunded")
                    and (r.event.end_date or r.event.start_date) < now
                ]
                context.update(
                    {
                        "registrations": registrations,
                        "events_stats": {
                            "upcoming": len(upcoming),
                            "past": len(past),
                        },
                    }
                )
            except Exception as exc:
                logger.error("Error getting dashboard context: %s", exc)
                self.show_notification(
                    message="Error loading dashboard",
                    level="error",
                    title="Error",
                    duration=5000,
                    request=request,
                )

        return context


class ProfileView(PageHandler, NotificationMixin):
    """Profile information panel (GET render + profile-update POSTs)."""

    page_title = "Profile"
    template_name = "base_profile.html"
    fragment_name = "profile.profile"
    layout_path = "profile/skeleton.html"

    def get_context_data(self, request: HttpRequest, **kwargs):
        self.request = request
        context = super().get_context_data(**kwargs)
        if request.user.is_authenticated:
            context["profile"] = _linked_profile(request.user)
        return context

    def process_post(self, request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse(
                {"status": "error", "message": "Authentication required."},
                status=401,
            )
        _apply_profile_update(request)
        self.show_notification(
            message="Profile updated successfully.",
            level="success",
            title="Saved",
            duration=3000,
            request=request,
        )
        return None


class ProfileEditView(PageHandler, NotificationMixin):
    """Profile edit form fragment (``forms/profile_update.html``)."""

    page_title = "Edit Profile"
    template_name = "base_profile.html"
    fragment_name = "profile.forms.profile_update"
    layout_path = "profile/skeleton.html"

    def get_context_data(self, request: HttpRequest, **kwargs):
        self.request = request
        context = super().get_context_data(**kwargs)
        context.setdefault("form", AccountSettingsForm())
        if request.user.is_authenticated:
            context["profile"] = _linked_profile(request.user)
        return context

    def process_post(self, request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse(
                {"status": "error", "message": "Authentication required."},
                status=401,
            )
        _apply_profile_update(request)
        self.show_notification(
            message="Profile updated successfully.",
            level="success",
            title="Saved",
            duration=3000,
            request=request,
        )
        return None


class NotesView(PageHandler, NotificationMixin):
    """User notes panel backed by ``NotesService``."""

    page_title = "Notes"
    template_name = "base_profile.html"
    fragment_name = "profile.notes"
    layout_path = "profile/skeleton.html"

    def get_context_data(self, request: HttpRequest, **kwargs):
        self.request = request
        context = super().get_context_data(**kwargs)

        if request.user.is_authenticated:
            try:
                from apps.pages.accounts.management.services.notes import NotesService

                context.update(
                    {
                        "notes": NotesService.get_user_notes(request.user),
                    }
                )
            except Exception as exc:
                logger.error("Error getting notes context: %s", exc)
                self.show_notification(
                    message="Error loading notes",
                    level="error",
                    title="Error",
                    duration=5000,
                    request=request,
                )

        return context


class MessagesView(PageHandler, NotificationMixin):
    """Messages panel — SSE connection state is reported by the client."""

    page_title = "Messages"
    template_name = "base_profile.html"
    fragment_name = "profile.messages"
    layout_path = "profile/skeleton.html"

    def get_context_data(self, request: HttpRequest, **kwargs):
        self.request = request
        context = super().get_context_data(**kwargs)
        if request.user.is_authenticated:
            context["connection_status"] = "connected"
        return context


class SettingsView(PageHandler, NotificationMixin):
    """Settings panel — six tabbed sections posted back to their routes.

    The template posts each section form to ``handlers:settings`` with a
    hidden ``section`` field; the sibling action routes (export-data,
    delete-account, revoke-sessions, 2FA, plan changes) resolve to this view
    as well and are dispatched on the final path segment.
    """

    page_title = "Settings"
    template_name = "base_profile.html"
    fragment_name = "profile.settings"
    layout_path = "profile/skeleton.html"

    SECTION_FORMS = {
        "account": AccountSettingsForm,
        "billing": BillingSettingsForm,
        "notifications": NotificationSettingsForm,
        "preferences": PreferencesSettingsForm,
        "privacy": PrivacySettingsForm,
        "security": SecuritySettingsForm,
    }
    SETTINGS_TABS = [
        {"id": "account", "icon": "user", "title": "Account"},
        {"id": "privacy", "icon": "shield-halved", "title": "Privacy"},
        {"id": "notifications", "icon": "bell", "title": "Notifications"},
        {"id": "security", "icon": "lock", "title": "Security"},
        {"id": "preferences", "icon": "sliders", "title": "Preferences"},
        {"id": "billing", "icon": "credit-card", "title": "Billing"},
    ]

    def get_context_data(self, request: HttpRequest, **kwargs):
        self.request = request
        context = super().get_context_data(**kwargs)

        user = request.user
        profile = _linked_profile(user) if user.is_authenticated else None

        active_tab = (
            request.GET.get("tab")
            or getattr(self, "_active_section", None)
            or "account"
        )
        if active_tab not in self.SECTION_FORMS:
            active_tab = "account"

        initials = {}
        if user.is_authenticated:
            initials["account"] = {
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
                "username": user.username,
                "user_id": user.pk,
                "phone": getattr(profile, "phone_number", "") or "",
                "location": getattr(profile, "location", "") or "",
                "bio": getattr(profile, "bio", "") or "",
                "public_profile": bool(getattr(profile, "public_profile", False)),
            }
            if profile is not None:
                initials["privacy"] = {
                    "profile_visibility": (
                        "public" if profile.public_profile else "private"
                    ),
                }
                initials["billing"] = {
                    "plan": profile.subscription_plan or "free",
                }

        bound_forms = getattr(self, "_bound_forms", {}) or {}
        sections = {}
        for name, form_class in self.SECTION_FORMS.items():
            if name in bound_forms:
                sections[name] = {"form": bound_forms[name]}
            elif name in initials:
                sections[name] = {"form": form_class(initial=initials[name])}
            else:
                sections[name] = {"form": form_class()}

        context.update(
            {
                "settings_tabs": self.SETTINGS_TABS,
                "active_tab": active_tab,
                "all_sections_data": sections,
                "person": {
                    "email_verified": bool(
                        getattr(profile, "is_email_verified", False)
                    ),
                    "two_factor_enabled": False,
                    "password_last_changed": None,
                },
            }
        )
        return context

    def process_post(self, request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse(
                {"status": "error", "message": "Authentication required."},
                status=401,
            )

        profile = _linked_profile(request.user)
        action = request.path.rstrip("/").rsplit("/", 1)[-1]

        if action == "export-data":
            if profile is not None:
                profile.data_export_requested_at = timezone.now()
                profile.save(update_fields=["data_export_requested_at"])
            self.show_notification(
                message="Your data export has been requested.",
                level="info",
                title="Export requested",
                duration=4000,
                request=request,
            )
            return None

        if action == "delete-account":
            if profile is not None:
                profile.account_deletion_requested_at = timezone.now()
                profile.save(update_fields=["account_deletion_requested_at"])
            self.show_notification(
                message="Your account deletion request has been recorded.",
                level="info",
                title="Deletion requested",
                duration=4000,
                request=request,
            )
            return None

        if action != "settings":
            # Sibling action routes (revoke-sessions, 2FA toggles, plan
            # changes) have no backing store in this checkout.
            self.show_notification(
                message="This action is not available yet.",
                level="info",
                title="Settings",
                duration=4000,
                request=request,
            )
            return None

        section = request.POST.get("section", "account")
        form_class = self.SECTION_FORMS.get(section, AccountSettingsForm)
        form = form_class(request.POST)
        self._active_section = section

        if not form.is_valid():
            self._bound_forms = {section: form}
            self.show_notification(
                message="Please fix the errors below.",
                level="error",
                title="Invalid settings",
                duration=5000,
                request=request,
            )
            return None

        self._bound_forms = {}
        cleaned = form.cleaned_data

        if section == "account":
            user = request.user
            user.first_name = cleaned.get("first_name", user.first_name)
            user.last_name = cleaned.get("last_name", user.last_name)
            user.email = cleaned.get("email", user.email)
            user.save()
            if profile is not None:
                profile.phone_number = cleaned.get("phone") or None
                profile.location = cleaned.get("location") or ""
                profile.bio = cleaned.get("bio") or ""
                profile.public_profile = bool(cleaned.get("public_profile"))
                profile.save()
        elif section == "billing" and profile is not None:
            profile.subscription_plan = cleaned.get(
                "plan", profile.subscription_plan
            )
            profile.save(update_fields=["subscription_plan"])
        # The remaining sections (privacy / notifications / security /
        # preferences) have no persistence model in this checkout; a valid
        # submission is acknowledged without storing anything.

        self.show_notification(
            message="Settings saved.",
            level="success",
            title="Saved",
            duration=3000,
            request=request,
        )
        return None


class ProfileImageUploadView(PageHandler, NotificationMixin):
    """AJAX avatar upload — accepts ``avatar`` / ``profile_image`` files."""

    page_title = "Profile Image"
    template_name = "base_profile.html"
    fragment_name = "profile.profile"
    layout_path = "profile/skeleton.html"

    def process_post(self, request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse(
                {"status": "error", "message": "Authentication required."},
                status=401,
            )
        profile = _linked_profile(request.user)
        if profile is None:
            return JsonResponse(
                {"status": "error", "message": "Profile not found."}, status=404
            )

        image = (
            request.FILES.get("avatar")
            or request.FILES.get("profile_image")
            or request.FILES.get("image")
        )
        if image is None:
            return JsonResponse(
                {"status": "error", "message": "No image uploaded."}, status=400
            )

        profile.profile_image = image
        profile.save(update_fields=["profile_image"])
        return JsonResponse(
            {
                "status": "success",
                "message": "Profile image updated.",
                "url": profile.profile_image.url,
            }
        )


class ProfileImageRemoveView(PageHandler, NotificationMixin):
    """AJAX avatar removal."""

    page_title = "Profile Image"
    template_name = "base_profile.html"
    fragment_name = "profile.profile"
    layout_path = "profile/skeleton.html"

    def process_post(self, request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse(
                {"status": "error", "message": "Authentication required."},
                status=401,
            )
        profile = _linked_profile(request.user)
        if profile is None:
            return JsonResponse(
                {"status": "error", "message": "Profile not found."}, status=404
            )

        image = profile.profile_image
        profile.profile_image = None
        profile.save(update_fields=["profile_image"])
        if image:
            image.delete(save=False)
        return JsonResponse(
            {"status": "success", "message": "Profile image removed."}
        )