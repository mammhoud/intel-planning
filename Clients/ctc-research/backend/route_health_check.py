"""End-to-end route/auth/admin sweep for the Operit Custom Platform Research Django app.

Runs against the project's configured database (dev SQLite fallback) using
Django's test client, so it can exercise authenticated pages without knowing
the admin password. Any status >= 400 or raised exception is reported.
"""

import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
os.environ.setdefault("DJANGO_SITE", "operit-custom-platform")

import django

django.setup()

from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

FAILURES = []
CHECKS = 0


def check(client, path, label, expect=(200,), method="get", data=None, headers=None):
    global CHECKS
    CHECKS += 1
    kwargs = {"HTTP_HOST": "127.0.0.1"}
    if headers:
        kwargs.update(headers)
    try:
        if method == "post":
            response = client.post(path, data or {}, **kwargs)
        else:
            response = client.get(path, **kwargs)
    except Exception as exc:  # noqa: BLE001 - report every unexpected failure
        FAILURES.append((label, path, "EXCEPTION", f"{type(exc).__name__}: {exc}"))
        return None
    if response.status_code not in expect:
            FAILURES.append(
            (
                label,
                path,
                str(response.status_code),
                f"{response.get('Content-Type', '')} {response.content[:200]!r}",
            )
        )
    return response


anon = Client()

print("\n── Anonymous public pages ──")
for path in [
    "/",
    "/about/",
    "/contact/",
    "/team/",
    "/events/",
    "/services/",
    "/faq/",
    "/pricing/",
    "/features/",
    "/projects/",
    "/products/",
    "/health/",
    "/health/database/",
    "/assets/health/",
    "/robots.txt",
    "/sitemap.xml",
    "/legal/policy/",
    "/legal/privacy/",
    "/legal/terms/",
    "/apis/auth/status/",
    "/apis/site/settings/",
    "/apis/navigation/",
    "/apis/pages/",
    "/components/lms/pages/about/",
    "/components/lms/pages/privacy/",
    "/components/lms/pages/terms/",
    "/fusion/introspection/",
    "/fusion/introspection/api/",
    "/static/css/fusion.css",
    "/static/js/app.js",
    "/static/bundles/operit-custom-platform/main-784097ec.css",
]:
    check(anon, path, "anon")

print("\n── Accounts / auth pages (anonymous) ──")
for path in [
    "/accounts/login/",
    "/accounts/signup/",
    "/accounts/password/reset/",
    "/accounts/password/reset/done/",
    "/accounts/password/change/",
    "/accounts/email/",
    "/accounts/confirm-email/",
    "/accounts/confirm-email/invalid-key/",
    "/accounts/password/reset/key/invalid-key/",
    "/accounts/3rdparty/",
    "/accounts/inactive/",
]:
    check(anon, path, "accounts", expect=(200, 302, 400))

print("\n── Accounts form flows ──")
check(
    anon,
    "/accounts/login/",
    "login-bad-credentials",
    method="post",
    data={"email-username": "nobody@example.com", "password": "definitely-wrong"},
    expect=(200,),
)
check(
    anon,
    "/accounts/login/",
    "login-missing-fields",
    method="post",
    data={},
    expect=(200,),
)
check(
    anon,
    "/accounts/password/reset/",
    "password-reset-known-address",
    method="post",
    data={"email": "admin@example.com"},
    expect=(200, 302),
)
check(
    anon,
    "/accounts/password/reset/",
    "password-reset-invalid-email",
    method="post",
    data={"email": "not-an-email"},
    expect=(200,),
)
check(
    anon,
    "/accounts/signup/",
    "signup-invalid",
    method="post",
    data={
        "email": "bad",
        "username": "x",
        "password1": "a",
        "password2": "b",
    },
    expect=(200, 302),
)
check(anon, "/accounts/login/", "login-htmx", headers={"HTTP_HX_REQUEST": "true"}, expect=(200,))

print("\n── Legal fragments (HTMX/Unpoly) ──")
check(anon, "/legal/privacy/", "legal-privacy-htmx", headers={"HTTP_HX_REQUEST": "true"}, expect=(200,))
check(anon, "/legal/terms/", "legal-terms-htmx", headers={"HTTP_HX_REQUEST": "true"}, expect=(200,))

print("\n── Profile pages (anonymous) ──")
for path in [
    "/profile/",
    "/profile/dashboard/",
    "/profile/settings/",
    "/profile/courses/",
    "/profile/certifications/",
    "/profile/notes/",
    "/profile/messages/",
    "/profile/blog/",
    "/profile/payments/",
]:
    check(anon, path, "profile-anon", expect=(200, 302))

print("\n── Authenticated profile pages ──")
User = get_user_model()
admin = User.objects.filter(is_superuser=True).first() or User.objects.first()
if admin is None:
    FAILURES.append(("auth", "-", "SKIPPED", "no user in dev database"))
else:
    authed = Client()
    authed.force_login(admin)
    for path in [
        "/profile/",
        "/profile/dashboard/",
        "/profile/settings/",
        "/profile/courses/",
        "/profile/certifications/",
        "/profile/notes/",
        "/profile/messages/",
        "/profile/blog/",
        "/profile/blog/create/",
        "/profile/payments/",
    ]:
        check(authed, path, "profile-auth", expect=(200, 302))
    check(authed, "/profile/dashboard/", "dashboard-htmx", headers={"HTTP_HX_REQUEST": "true"}, expect=(200,))
    check(authed, "/profile/settings/", "settings-htmx", headers={"HTTP_HX_REQUEST": "true"}, expect=(200,))
    check(authed, "/profile/dashboard/", "dashboard-json", headers={"HTTP_ACCEPT": "application/json"}, expect=(200,))

    print("\n── Wagtail admin pages ──")
    admin_paths = ["/admin/", "/admin/pages/", "/admin/images/", "/admin/documents/", "/admin/account/", "/admin/users/"]
    for name in ["wagtailadmin_explore_root", "wagtailadmin_account"]:
        try:
            admin_paths.append(reverse(name))
        except Exception:  # noqa: BLE001 - optional route names differ by version
            pass
    try:
        from wagtail.models import Page

        page = Page.objects.filter(depth__gt=2).first()
        if page is not None:
            admin_paths.append(reverse("wagtailadmin_pages:edit", args=[page.pk]))
            admin_paths.append(reverse("wagtailadmin_explore", args=[page.get_parent().pk]))
    except Exception:  # noqa: BLE001 - admin route names are optional
        pass
    for path in sorted(set(admin_paths)):
        check(authed, path, "wagtail-admin", expect=(200, 302))

print(f"\n── {CHECKS} checks, {len(FAILURES)} failure(s) ──")
for label, path, status, detail in FAILURES:
    print(f"FAIL [{label}] {path} -> {status} {detail}")
if FAILURES:
    sys.exit(1)
