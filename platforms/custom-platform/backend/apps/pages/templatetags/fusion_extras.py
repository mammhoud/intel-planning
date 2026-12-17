"""Custom Platforms Landing template filters for the backend render road."""

from django import template
from django.utils.html import conditional_escape
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def class_name(value):
    """Return the model class name of a page (e.g. ``PhasePage``).

    Django templates cannot resolve ``__class__`` directly; the HTMX fragment
    template uses this filter to pick the phase/prompt fragment road.
    """
    return value.__class__.__name__


@register.simple_tag
def hx_nav(href: str, target: str = "", swap: str = "") -> str:
    """Render the HTMX navigation attributes for an internal page link.

    Reads the fragment contract (``apps.handlers.fragments``) — the same
    declaration the Astro shell renders its attributes from and the
    ``/fragment/pages/<slug>/`` endpoint serves — so a header link swaps the
    content region instead of doing a full navigation, and a link that is NOT
    fragment-backed renders nothing (the plain ``href`` keeps working):

        <a href="{{ item.href }}" {% hx_nav item.href %}>…</a>

    The ``data-fusion-nav`` marker lets the post-swap runtime
    (``frontend/src/fusion/nav.ts`` / the inline mirror in base.html) refresh
    the active state after the fragment lands.
    """
    from apps.handlers.fragments import configured_options, spec_for_route

    spec = spec_for_route(href)
    if spec is None:
        return ""

    options = configured_options()
    target = target or str(options.get("target") or "#page-region")
    swap = swap or str(options.get("swap") or "innerHTML")

    endpoint = spec.endpoint_for(spec.slug)
    attributes = {
        "hx-get": endpoint,
        "hx-target": target,
        "hx-swap": swap,
        "hx-push-url": spec.route or href,
        "data-fusion-nav": "",
    }
    rendered = " ".join(
        f'{key}="{conditional_escape(value)}"' if value != "" else key
        for key, value in attributes.items()
    )
    return mark_safe(rendered)
