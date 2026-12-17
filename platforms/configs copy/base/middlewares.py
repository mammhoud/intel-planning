import importlib

from django.core.exceptions import AppRegistryNotReady, ImproperlyConfigured

__all__ = ("MIDDLEWARE", "REQUIRED_MIDDLEWARE")


# MIDDLEWARE
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#middleware
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    # "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "wagtail.contrib.redirects.middleware.RedirectMiddleware",
    "simple_history.middleware.HistoryRequestMiddleware",
    # Cookie & Theme Middleware
    "core.middleware.CookieConsentMiddleware",
    "core.middleware.ThemeMiddleware",
    "core.middleware.MediaRequestLoggingMiddleware",
    # "django.contrib.auth.middleware.LoginRequiredMiddleware",
    "django_fusion.core.middlewares.language.DefaultLanguageMiddleware",
    # Role-Based Access Middleware (enforces group-level permissions)
    "django_fusion.core.middlewares.access.RoleBasedAccessMiddleware",
]

# Entries whose absence is not an error the app can report: it just behaves
# differently. The language middleware is the reference case — without it every
# request is answered in the default language and the switcher's `lang`/`dir`
# disagree with the copy, with nothing in the logs.
REQUIRED_MIDDLEWARE = (
    "django_fusion.core.middlewares.language.DefaultLanguageMiddleware",
)


def _load_error(path: str):
    """Return why *path* is unavailable, or ``None`` when the entry can stay.

    ``AppRegistryNotReady`` means the module is installed but imports Django
    models, which cannot happen while settings are still being built — the
    middleware modules of django_fusion are exactly that. Reading it as
    "missing" is what used to drop entries (and silently disable the language
    middleware). Anything else that fails is a real absence, and a wrong class
    name in a present module is Django's own loud error when it loads the
    handler.
    """
    if path.startswith(("django.", "allauth.")):
        return None
    module_name, _, class_name = path.rpartition(".")
    try:
        module = importlib.import_module(module_name)
    except AppRegistryNotReady:
        return None
    except Exception as exc:  # the install, not the configuration, decides this
        return exc
    if not hasattr(module, class_name):
        return AttributeError(f"{module_name} has no attribute {class_name!r}")
    return None


_load_errors = {}
for _entry in MIDDLEWARE:
    _error = _load_error(_entry)
    if _error is not None:
        _load_errors[_entry] = _error
MIDDLEWARE = [entry for entry in MIDDLEWARE if entry not in _load_errors]

# The filter above lets a checkout without an optional feature still boot,
# which also means an *absent* install of a required feature looks like "feature
# off". Required entries never take that path: fail while importing settings,
# so `manage.py check`, tests, and the server all stop with the reason.
_missing = [entry for entry in REQUIRED_MIDDLEWARE if entry in _load_errors]
if _missing:
    raise ImproperlyConfigured(
        "Required middleware could not be imported, and would otherwise be "
        "dropped silently:\n"
        + "\n".join(
            f"  {entry}: {type(_load_errors[entry]).__name__}: {_load_errors[entry]}"
            for entry in _missing
        )
        + "\nInstall/point the active environment at django_fusion "
        "(the class must exist at that dotted path); see configs/base/middlewares.py."
    )
