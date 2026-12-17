"""Wagtail admin hooks for the Branding application.

Skins the Wagtail admin with the Operit Custom Platform Research Swiss Industrial Print
system. The stylesheet is injected into every admin page through the
documented ``insert_global_admin_css`` hook, which Wagtail renders inside
``wagtailadmin/admin_base.html`` immediately after ``wagtailadmin/css/core.css``
— so the skin always loads last and wins the cascade without ``!important``
being needed for variable overrides.

Keeping the skin here (rather than in a settings constant) means it follows
the admin wherever it is mounted, including sub-path deployments.
"""

from django.templatetags.static import static
from django.utils.html import format_html

from wagtail import hooks

ADMIN_SKIN = "css/wagtail-admin.css"


@hooks.register("insert_global_admin_css")
def admin_skin_css():
    """Inject the Operit Custom Platform Research admin skin into every Wagtail admin page."""
    return format_html('<link rel="stylesheet" href="{}">', static(ADMIN_SKIN))
