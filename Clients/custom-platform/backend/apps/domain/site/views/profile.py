"""Tabbed account profile — the canonical ``/profile/`` surface.

One page, one URL space, N tabs. Every tab has a real URL
(``/profile/settings/<tab>/``) so the surface works with JavaScript disabled,
and an HTMX road on the *same* URL (``HX-Request`` returns only the panel) so
switching a tab swaps just the panel. ``fragment_name`` follows the
django-fusion convention for identifying a fragment
(``django_fusion.core.context._context_mixins``): ``profile.<tab>``.

Storage note: every field read or written here already exists on ``Person``
(or on the blog/learning models) — no new schema, so
``manage.py makemigrations --check`` stays clean.
"""

from __future__ import annotations

from django import forms
from django.conf import settings
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from urllib.parse import quote

from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views.generic import View

from apps.domain.models import Person
from apps.domain.services.profiles import card_for_user
from core.permissions import can

#: Tab slug → label, in rendered order.
PROFILE_TABS: tuple[tuple[str, str], ...] = (
    ("overview", _("Overview")),
    ("details", _("Details")),
    ("photo", _("Photo")),
    ("learning", _("Learning")),
    ("orders", _("Orders")),
    ("blog", _("Blog")),
    ("notifications", _("Notifications")),
    ("privacy", _("Privacy")),
    ("security", _("Security")),
)

#: Staff/editor-only tab, appended by :func:`visible_tabs`.
MODERATION_TAB: tuple[str, str] = ("moderation", _("Moderation"))

TAB_SLUGS = tuple(slug for slug, _label in PROFILE_TABS)
DEFAULT_TAB = "overview"

PAGE_TEMPLATE = "pages/profile.html"
PANEL_TEMPLATE = "pages/partials/profile_panel.html"
PANEL_TARGET = "#profile-panel"


# ── Forms — ModelForms over EXISTING Person fields only ────────────────────


class ProfileDetailsForm(forms.ModelForm):
    """The learner's own contact, professional and social details.

    ``email`` is the allauth account address, not a new Person column: saving
    this form keeps the account and the profile row in sync so the address
    used for order confirmations is the one the learner actually controls.
    """

    email = forms.EmailField(required=False, label=_("Account email"))

    class Meta:
        model = Person
        fields = [
            "first_name",
            "last_name",
            "full_name",
            "display_name",
            "phone_number",
            "job_title",
            "company",
            "department",
            "bio",
            "website",
            "linkedin_url",
            "github_url",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        #: Address queued for confirmation by the last save, if any.
        self.pending_email = ""
        if self.instance is not None and self.instance.user_id:
            self.fields["email"].initial = self.instance.user.email

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if not email:
            return email
        User = self.instance.user.__class__
        conflict = User.objects.filter(email__iexact=email)
        if self.instance.user_id:
            conflict = conflict.exclude(pk=self.instance.user_id)
        if conflict.exists():
            raise forms.ValidationError(_("That email address already belongs to another account."))
        try:
            from allauth.account.models import EmailAddress

            owned = EmailAddress.objects.filter(email__iexact=email)
            if self.instance.user_id:
                owned = owned.exclude(user_id=self.instance.user_id)
            if owned.exists():
                raise forms.ValidationError(
                    _("That email address already belongs to another account.")
                )
        except forms.ValidationError:
            raise
        except Exception:
            pass
        return email

    def save(self, commit=True):
        person = super().save(commit=False)
        email = (self.cleaned_data.get("email") or "").strip()
        if email:
            person.email = email
        if commit:
            person.save()
            if person.user_id and email:
                user = person.user
                if email.lower() != (user.email or "").strip().lower():
                    self._request_email_change(user, email)
        return person

    def _request_email_change(self, user, email: str) -> None:
        """Queue an allauth confirmation — never self-verify a new address.

        A changed address must pass the signed confirmation link before it can
        become the login identity; otherwise anyone holding a session could
        claim an address they do not control. ``User.email`` stays on the old,
        verified address until allauth promotes the confirmed one.
        """
        try:
            from allauth.account.models import EmailAddress
        except Exception:  # allauth unavailable — nothing to sync
            return
        self.pending_email = email
        request = getattr(self, "request", None)
        try:
            if request is not None:
                EmailAddress.objects.add_email(request, user, email, confirm=True)
                return
        except Exception:
            pass
        try:
            EmailAddress.objects.get_or_create(
                user=user,
                email=email,
                defaults={"verified": False, "primary": False},
            )
        except Exception:
            pass


class ProfilePhotoForm(forms.ModelForm):
    """The profile image — an existing field on Person, not a new one."""

    MAX_BYTES = 5 * 1024 * 1024

    class Meta:
        model = Person
        fields = ["profile_image"]

    def clean_profile_image(self):
        image = self.cleaned_data.get("profile_image")
        if image is None or not hasattr(image, "size"):
            return image
        if image.size > self.MAX_BYTES:
            raise forms.ValidationError(_("Please upload an image smaller than 5 MB."))
        content_type = getattr(image, "content_type", "") or ""
        if content_type and not content_type.startswith("image/"):
            raise forms.ValidationError(
                _("Please upload an image file (JPEG, PNG or WebP).")
            )
        return image


class ProfilePrivacyForm(forms.ModelForm):
    """Who can see this profile and how it can be contacted."""

    class Meta:
        model = Person
        fields = [
            "public_profile",
            "profile_visibility",
            "show_email",
            "allow_contact",
            "show_online_status",
            "allow_search_indexing",
            "share_usage_data",
        ]


class ProfileNotificationsForm(forms.ModelForm):
    """Delivery preferences already stored on Person."""

    class Meta:
        model = Person
        fields = [
            "email_notifications",
            "newsletter_notifications",
            "marketing_emails",
            "course_updates_notifications",
            "instructor_messages_notifications",
            "weekly_reports_notifications",
            "assignment_notifications",
            "forum_activity_notifications",
            "deadline_reminders_notifications",
            "notification_frequency",
        ]


#: Slugs that write to the database; everything else is read-only.
FORM_TABS: dict[str, type[forms.ModelForm]] = {
    "details": ProfileDetailsForm,
    "photo": ProfilePhotoForm,
    "privacy": ProfilePrivacyForm,
    "notifications": ProfileNotificationsForm,
}


def is_htmx(request) -> bool:
    """Recognize HTMX requests without treating ``HX-Request: false`` as true."""
    header = (request.headers.get("HX-Request") or "").strip().lower()
    return header in {"true", "1", "yes", "on"}


def person_for(user) -> Person | None:
    """The ``Person`` attached to this account, created on first access.

    Sign-up creates the Django user through allauth, not the domain Person.
    Creating the linked profile lazily is what lets a new account edit its
    details instead of hitting a dead "contact support" panel. The row is
    seeded only from account fields that already exist; nothing is invented.
    """
    if user is None or not getattr(user, "is_authenticated", False):
        return None
    person, _created = Person.objects.get_or_create(
        user=user,
        defaults={
            "email": user.email or "",
            "first_name": user.first_name or "",
            "last_name": user.last_name or "",
            "full_name": user.get_full_name() or user.email or user.username,
            "profile_type": Person.ProfileType.CONTACT,
            "status": Person.Status.ACTIVE,
            "is_registered": True,
            "registration_date": timezone.now(),
            "profile_completion": 0,
        },
    )
    return person


def visible_tabs(user) -> tuple[tuple[str, str], ...]:
    """Tabs for this account — role-gated moderation is appended last."""
    tabs = list(PROFILE_TABS)
    try:
        if can(user, "article.moderate"):
            tabs.append(MODERATION_TAB)
    except Exception:
        pass
    return tuple(tabs)


def roles_for_user(user) -> list[str]:
    """Human role labels for the overview (group roles plus staff flags)."""
    roles: list[str] = []
    try:
        roles.extend(user.groups.values_list("name", flat=True))
    except Exception:
        pass
    if getattr(user, "is_superuser", False):
        roles.append("Superuser")
    elif getattr(user, "is_staff", False):
        roles.append("Staff")
    return roles


def profile_stats(user, person: Person | None) -> dict:
    """Small, real counts for the overview — never invented metrics."""
    stats = {
        "completion": 0,
        "courses": 0,
        "articles": 0,
        "orders": 0,
    }
    if person is not None:
        stats["completion"] = person.profile_completion_details["percentage"]
    try:
        from plugins.learning.models import Enrollment

        stats["courses"] = Enrollment.objects.filter(user=user).count()
    except Exception:
        pass
    try:
        from plugins.blog.models import Article

        stats["articles"] = Article.objects.filter(author=user).count()
    except Exception:
        pass
    try:
        from plugins.ecomm.models import Order

        stats["orders"] = Order.objects.filter(user=user).count()
    except Exception:
        pass
    return stats


def form_for_tab(tab: str, person: Person | None, data=None, files=None, user=None):
    """Bound (POST) or unbound (GET) form for a tab, or ``None`` if read-only."""
    if tab == "security":
        if user is None or not getattr(user, "is_authenticated", False):
            return None
        return PasswordChangeForm(user, data=data)
    form_class = FORM_TABS.get(tab)
    if form_class is None or person is None:
        return None
    if data is None:
        return form_class(instance=person)
    return form_class(data=data, files=files, instance=person)


def tab_context(
    request,
    tab: str,
    person: Person | None,
    form=None,
    tabs: tuple[tuple[str, str], ...] | None = None,
) -> dict:
    """Everything a tab needs — built once, used by both render roads."""
    tabs = tabs or visible_tabs(request.user)
    context: dict = {
        "tab": tab,
        "tabs": [
            {"slug": slug, "label": label, "active": slug == tab}
            for slug, label in tabs
        ],
        "person": person,
        "form": form,
        "panel_target": PANEL_TARGET,
        "enrollments": [],
        "articles": [],
        "orders": [],
        "rows": [],
        "table_headers": TAB_HEADERS.get(tab, []),
        "roles": roles_for_user(request.user),
        "profile_stats": profile_stats(request.user, person),
        # The shared public card (C6) — the same payload and partial the
        # /people/<username>/ road renders, so a member previews their own
        # public card on the overview tab.
        "profile_card": card_for_user(request.user, request.user),
    }

    if person is None:
        return context

    if tab == "learning":
        # Every verified entitlement, whatever its status — a paused
        # subscription must stay on the list, or the member loses the only
        # control that resumes it.
        from plugins.learning.models import Enrollment

        context["enrollments"] = list(
            Enrollment.objects.filter(user=request.user)
            .verified()
            .select_related("course")
            .order_by("-enrolled_at")[:20]
        )
        context["rows"] = _enrollment_rows(context["enrollments"])
    elif tab == "blog":
        from plugins.blog.models import Article

        context["articles"] = list(
            Article.objects.filter(author=request.user).order_by("-created_at")[:20]
        )
        context["rows"] = _article_rows(context["articles"])
    elif tab == "orders":
        from plugins.ecomm.models import Order

        session_ids = request.session.get("ecomm_order_ids") or []
        orders = Order.objects.all()
        if session_ids:
            orders = orders.filter(Q(user=request.user) | Q(pk__in=session_ids))
        else:
            orders = orders.filter(user=request.user)
        context["orders"] = list(
            orders.prefetch_related("items__product", "items__course")
            .distinct()
            .order_by("-created_at")[:20]
        )
        context["rows"] = _order_rows(context["orders"])
    return context


# ── django-fusion table rows ───────────────────────────────────────────────
# The profile's data tabs render through ``{% comp "components/table.html" %}``
# (explicit headers/rows mode), so every list the account shows is the same
# component the rest of the product uses.  Row cells are built here — the
# template is a component consumer, not a business-logic layer.


def _enrollment_rows(enrollments) -> list[list[str]]:
    """Subscription rows: the session, its state, progress, and controls."""
    from django.utils.html import format_html

    from plugins.learning.models import Enrollment

    rows: list[list[str]] = []
    for enrollment in enrollments:
        course = enrollment.course
        paused = enrollment.status == Enrollment.Status.CANCELLED
        resume = (
            format_html(
                '<button type="button" class="btn btn-sm btn-outline-primary"'
                ' hx-post="/profile/settings/learning/enrollment/{}/active/"'
                ' hx-target="#profile-panel" hx-swap="innerHTML">{}</button>',
                enrollment.pk,
                _("Resume"),
            )
            if paused
            else format_html(
                '<button type="button" class="btn btn-sm btn-outline-secondary"'
                ' hx-post="/profile/settings/learning/enrollment/{}/cancelled/"'
                ' hx-target="#profile-panel" hx-swap="innerHTML"'
                ' hx-confirm="{}">{}</button>',
                enrollment.pk,
                _("Pause this subscription?"),
                _("Pause"),
            )
        )
        controls = format_html(
            '<a class="btn btn-sm btn-primary" href="{}">{}</a> {}',
            course.get_absolute_url(),
            _("Continue"),
            resume,
        )
        progress = format_html(
            '<div class="progress" role="progressbar" aria-valuenow="{}"'
            ' aria-valuemin="0" aria-valuemax="100" style="height:.4rem;min-width:6rem;">'
            '<div class="progress-bar" style="width:{}%"></div></div>'
            '<span class="small text-muted">{}%</span>',
            enrollment.progress,
            enrollment.progress,
            enrollment.progress,
        )
        rows.append(
            [
                format_html(
                    '<a href="{}" class="fw-semibold text-decoration-none">{}</a>',
                    course.get_absolute_url(),
                    course.title,
                ),
                format_html(
                    '<span class="badge {}">{}</span>',
                    "text-bg-secondary" if paused else "text-bg-success",
                    enrollment.get_status_display(),
                ),
                progress,
                format_html(
                    '<span class="small text-muted">{}</span>',
                    enrollment.enrolled_at.strftime("%b j, Y"),
                ),
                controls,
            ]
        )
    return rows


def _order_rows(orders) -> list[list[str]]:
    """Order history rows through the same table component."""
    from django.utils.html import format_html

    rows: list[list[str]] = []
    for order in orders:
        rows.append(
            [
                format_html(
                    '<a href="/components/ecomm/orders/{}/" class="fw-semibold text-decoration-none">{} #{}</a>',
                    order.pk,
                    _("Order"),
                    order.pk,
                ),
                format_html(
                    '<span class="small text-muted">{}</span>',
                    order.created_at.strftime("%b j, Y"),
                ),
                format_html(
                    '<span class="badge text-bg-light border">{}</span>',
                    order.get_status_display(),
                ),
                format_html(
                    '<span class="font-monospace">{}</span>',
                    f"{order.total:.2f}",
                ),
            ]
        )
    return rows


def _article_rows(articles) -> list[list[str]]:
    """The member's own articles — status and updated date, no edit surface."""
    from django.utils.html import format_html

    from plugins.blog.models import Article

    rows: list[list[str]] = []
    for article in articles:
        rows.append(
            [
                format_html(
                    '<span class="fw-semibold">{}</span>',
                    article.title,
                ),
                format_html(
                    '<span class="badge {}">{}</span>',
                    "text-bg-success"
                    if article.status == Article.PUBLISHED
                    else "text-bg-light border",
                    article.get_status_display(),
                ),
                format_html(
                    '<span class="small text-muted">{}</span>',
                    article.created_at.strftime("%b j, Y"),
                ),
            ]
        )
    return rows


#: Table headers per data tab — the fusion table component renders them.
TAB_HEADERS: dict[str, list[dict]] = {
    "learning": [
        {"label": _("Session")},
        {"label": _("Status")},
        {"label": _("Progress")},
        {"label": _("Enrolled")},
        {"label": _("Controls")},
    ],
    "orders": [
        {"label": _("Order")},
        {"label": _("Date")},
        {"label": _("Status")},
        {"label": _("Total")},
    ],
    "blog": [
        {"label": _("Article")},
        {"label": _("Status")},
        {"label": _("Written")},
    ],
}


class EnrollmentControlView(View):
    """Pause/resume one subscription from the profile's learning tab.

    The generic ``/learning/enrollment/<id>/status/`` endpoint answers JSON for
    the course page's island; the profile table needs an HTML fragment back, so
    this view writes the same status through the same model and re-renders the
    learning panel into ``#profile-panel`` — the same tab the click came from,
    so the row reflects its new state without a page reload.
    """

    VALID = {"active", "cancelled", "completed"}

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            target = f"{settings.LOGIN_URL}?next={quote(request.get_full_path())}"
            if is_htmx(request):
                response = HttpResponse(status=204)
                response["HX-Redirect"] = target
                return response
            return redirect(target)
        if kwargs.get("status") not in self.VALID:
            raise Http404(f"Unknown enrollment status {kwargs.get('status')!r}")
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        from plugins.learning.models import Enrollment

        enrollment = (
            Enrollment.objects.select_related("course")
            .filter(pk=kwargs["pk"], user=request.user)
            .first()
        )
        if enrollment is None:
            raise Http404("No such enrollment for this account")
        enrollment.status = kwargs["status"]
        enrollment.save(update_fields=["status"])

        context = tab_context(request, "learning", person_for(request.user), tabs=visible_tabs(request.user))
        response = render(request, PANEL_TEMPLATE, context)
        response["Cache-Control"] = "private, no-store, max-age=0"
        response["Vary"] = "Cookie, HX-Request"
        response["HX-Retarget"] = "#profile-panel"
        return response


class ProfileTabView(View):
    """One profile tab: the full document, or just its panel over HTMX.

    Mounted three times — ``/profile/``, ``/profile/settings/`` and
    ``/profile/settings/<tab>/`` — so there is a single profile URL space and
    every tab is shareable and bookmarkable.
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            target = f"{settings.LOGIN_URL}?next={quote(request.get_full_path())}"
            if is_htmx(request):
                # HTMX would otherwise follow the 302 and swap the login page
                # into the panel; hand it a client-side redirect instead.
                response = HttpResponse(status=204)
                response["HX-Redirect"] = target
                return response
            return redirect(target)

        tab = kwargs.get("tab") or DEFAULT_TAB
        self.tabs = visible_tabs(request.user)
        if tab not in {slug for slug, _label in self.tabs}:
            raise Http404(f"Unknown profile tab {tab!r}")

        self.tab = tab
        # django-fusion fragment convention — identifies this tab's fragment.
        self.fragment_name = f"profile.{tab}"
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        person = person_for(request.user)
        return self._render(
            request, person, form_for_tab(self.tab, person, user=request.user)
        )

    def post(self, request, *args, **kwargs):
        person = person_for(request.user)
        form = form_for_tab(
            self.tab,
            person,
            data=request.POST,
            files=request.FILES,
            user=request.user,
        )
        if form is not None:
            form.request = request
        saved = False
        pending_email = ""
        if form is not None and form.is_valid():
            form.save()
            # Captured before rebinding: the fresh form forgets the request.
            pending_email = getattr(form, "pending_email", "") or ""
            if self.tab == "security":
                # Keep the current session signed in after a password change.
                update_session_auth_hash(request, form.user)
            saved = True
            # Rebind unbound so the panel renders the saved values, not a
            # "successfully submitted" form state.
            form = form_for_tab(self.tab, person, user=request.user)
        return self._render(request, person, form, saved=saved, pending_email=pending_email)

    def _render(
        self, request, person, form, saved: bool = False, pending_email: str = ""
    ):
        context = tab_context(request, self.tab, person, form, tabs=self.tabs)
        context["saved"] = saved
        context["pending_email"] = pending_email
        response = render(
            request, PANEL_TEMPLATE if is_htmx(request) else PAGE_TEMPLATE, context
        )
        # Private-tab contract (register C6 / W5.4): every profile response is
        # per-account, so no shared cache may store one.  ``Vary: Cookie``
        # keeps a proxy from serving one member's panel to another; the HTMX
        # panel swap response varies on the same headers it requests.
        response["Cache-Control"] = "private, no-store, max-age=0"
        response["Vary"] = "Cookie, HX-Request"
        if is_htmx(request):
            # Keep the address bar (and a copied URL) on the tab's real URL.
            response["HX-Push-Url"] = reverse(
                "pages:profile_settings_tab", kwargs={"tab": self.tab}
            )
        return response
