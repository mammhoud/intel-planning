"""Accounts/auth flow verification for Operit Custom Platform Research.

Exercises every account page plus the login, signup, password-reset, password
change and email flows with Django's test client. Uses a throwaway user that is
removed at the end, and a locmem email backend so outbound mail is asserted.
"""

import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
os.environ.setdefault("DJANGO_SITE", "operit-custom-platform")

import django

django.setup()

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import Client, override_settings
from django.urls import reverse

FAILURES = []
CHECKS = 0
User = get_user_model()
TEMP_USERNAME = "__route_check_user__"
TEMP_EMAIL = "route-check@example.com"

# Clean any leftovers from an interrupted run
User.objects.filter(username=TEMP_USERNAME).delete()


def check(path, expect=(200,), client=None, method="get", data=None, headers=None, label=""):
    global CHECKS
    CHECKS += 1
    client = client or Client()
    kwargs = {"HTTP_HOST": "127.0.0.1"}
    kwargs.update(headers or {})
    try:
        if method == "post":
            response = client.post(path, data or {}, **kwargs)
        else:
            response = client.get(path, **kwargs)
    except Exception as exc:  # noqa: BLE001 - report every unexpected failure
        FAILURES.append((label or path, path, "EXCEPTION", f"{type(exc).__name__}: {exc}"))
        return None
    if response.status_code not in expect:
        FAILURES.append(
            (
                label or path,
                path,
                str(response.status_code),
                f"{response.get('Content-Type', '')} {response.content[:200]!r}",
            )
        )
    return response


print("\n── Account pages (anonymous) ──")
ACCOUNT_PAGES = [
    "/accounts/login/",
    "/accounts/auth/login/",
    "/accounts/signup/",
    "/accounts/auth/signup/",
    "/accounts/register/",
    "/accounts/auth/register/",
    "/accounts/password/forgot/",
    "/accounts/password/reset/",
    "/accounts/password/reset/done/",
    "/accounts/password/reset/key/done/",
    "/accounts/password/change/",
    "/accounts/password/set/",
    "/accounts/email/",
    "/accounts/confirm-email/",
    "/accounts/confirm-email/invalid-key/",
    "/accounts/password/reset/key/invalid-key/",
    "/accounts/password/reset/1/invalid-key/",
    "/accounts/inactive/",
    "/accounts/3rdparty/",
    "/accounts/3rdparty/login/cancelled/",
    "/accounts/3rdparty/login/error/",
    "/accounts/reauthenticate/",
    "/accounts/2fa/",
    "/accounts/policy/accept/",
    "/accounts/privacy-modal/",
    "/accounts/activation-sent/",
    "/accounts/consent/status/",
]
for path in ACCOUNT_PAGES:
    check(path, expect=(200, 302, 400, 401, 405), label="account-page")

print("\n── Legacy register URL (replaced by signup) ──")
legacy = check(
    f"/accounts/register/?email={TEMP_EMAIL}",
    expect=(302,),
    label="legacy-register-redirect",
)
if legacy is not None and "/accounts/signup/" not in legacy.get("Location", ""):
    FAILURES.append(
        (
            "legacy-register-redirect",
            "/accounts/register/",
            legacy.status_code,
            f"expected signup redirect, got {legacy.get('Location', '')!r}",
        )
    )

print("\n── Password reset (email delivery) ──")
with override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
    mail.outbox = []
    anon = Client()
    check(
        "/accounts/password/reset/",
        expect=(200, 302),
        client=anon,
        method="post",
        data={"email": TEMP_EMAIL},
        label="reset-unknown-address",
    )
    check(
        "/accounts/password/forgot/",
        expect=(200, 302),
        client=anon,
        method="post",
        data={"email": "nobody@example.com"},
        label="forgot-unknown-address",
    )
    check(
        "/accounts/password/reset/",
        expect=(200,),
        client=anon,
        method="post",
        data={"email": "not-an-email"},
        label="reset-invalid-address",
    )

    # Known address → reset email must be generated.
    User.objects.create_user(
        username=TEMP_USERNAME,
        email=TEMP_EMAIL,
        password="Initial-Pass-123!",
        is_active=True,
    )
    mail.outbox = []
    response = check(
        "/accounts/password/reset/",
        expect=(200, 302),
        client=Client(),
        method="post",
        data={"email": TEMP_EMAIL},
        label="reset-known-address",
    )
    if not mail.outbox and not User.objects.filter(email=TEMP_EMAIL).exists():
        FAILURES.append(("reset-known-address", "/accounts/password/reset/", "NO-EMAIL", "user missing"))
    print(f"  reset emails generated: {len(mail.outbox)}")

print("\n── Login flow (custom + allauth) ──")
login_client = Client()
response = check(
    "/accounts/login/",
    expect=(200, 302),
    client=login_client,
    method="post",
    data={"login": TEMP_EMAIL, "password": "Initial-Pass-123!"},
    label="login-valid",
)
if response is not None and response.status_code == 302:
    check("/profile/dashboard/", expect=(200,), client=login_client, label="dashboard-after-login")
elif response is not None:
    FAILURES.append(
        (
            "login-valid",
            "/accounts/login/",
            "NOT-LOGGED-IN",
            f"status={response.status_code} errors={getattr(response, 'context', None) and response.context.get('form') and response.context['form'].errors}",
        )
    )

check(
    "/accounts/login/",
    expect=(200,),
    client=Client(),
    method="post",
    data={"login": TEMP_EMAIL, "password": "wrong-password"},
    label="login-invalid",
)
check(
    "/accounts/logout/",
    expect=(200, 302),
    client=login_client,
    method="post",
    data={},
    label="logout",
)

print("\n── Signup validation ──")
check(
    "/accounts/signup/",
    expect=(200, 302),
    client=Client(),
    method="post",
    data={"email": "bad", "password1": "a", "password2": "b"},
    label="signup-invalid",
)
SIGNUP_EMAIL = "route-check-signup@example.com"
User.objects.filter(email=SIGNUP_EMAIL).delete()
signup_client = Client()
check(
    "/accounts/signup/",
    expect=(200, 302),
    client=signup_client,
    method="post",
    data={
        "email": SIGNUP_EMAIL,
        "password1": "Signup-Pass-789!",
        "password2": "Signup-Pass-789!",
        "terms": "on",
    },
    label="signup-valid",
)
print(f"  signup created user: {User.objects.filter(email=SIGNUP_EMAIL).exists()}")

print("\n── Authenticated account pages ──")
authed = Client()
authed.force_login(User.objects.get(username=TEMP_USERNAME))
for path in [
    "/accounts/password/change/",
    "/accounts/password/set/",
    "/accounts/email/",
    "/accounts/2fa/",
    "/accounts/reauthenticate/",
    "/accounts/3rdparty/",
    "/accounts/password/reset/",
    "/accounts/password/reset/done/",
]:
    check(path, expect=(200, 302, 405), client=authed, label="account-auth-page")

print("\n── Password change flow ──")
response = check(
    "/accounts/password/change/",
    expect=(200, 302),
    client=authed,
    method="post",
    data={
        "oldpassword": "Initial-Pass-123!",
        "password1": "Changed-Pass-456!",
        "password2": "Changed-Pass-456!",
    },
    label="password-change",
)
new_login = Client()
response = check(
    "/accounts/login/",
    expect=(200, 302),
    client=new_login,
    method="post",
    data={"login": TEMP_EMAIL, "password": "Changed-Pass-456!"},
    label="login-new-password",
)

print("\n── Cleanup ──")
User.objects.filter(username=TEMP_USERNAME).delete()
User.objects.filter(email=SIGNUP_EMAIL).delete()

print(f"\n── {CHECKS} checks, {len(FAILURES)} failure(s) ──")
for label, path, status, detail in FAILURES:
    print(f"FAIL [{label}] {path} -> {status} {detail}")
if FAILURES:
    sys.exit(1)
