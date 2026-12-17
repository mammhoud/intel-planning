"""Test package bootstrap — applies environment workarounds before any test runs."""
import os, sys

# Ensure the right Django settings module is used
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tests.test_settings')

# ``unfold`` is stubbed below because the admin theme is not installed in this
# test environment. ``wagtail.contrib.redirects`` stays installed: its
# middleware queries ``wagtailcore_redirect`` on every response, so dropping
# the app removes the table and every request 500s with "no such table".

# Bootstrap unfold stub
import django
sys.modules.setdefault('unfold', type(django)('unfold'))
sys.modules['unfold'].__version__ = '1.0.0'
sys.modules.setdefault('unfold.admin', type(django)('unfold.admin'))

from django.contrib import admin as _admin
class ModelAdmin(_admin.ModelAdmin):
    compressed_fields = ()
    warn_unsaved_changes = False
    list_filter_submit = False
class StackedInline(_admin.StackedInline): pass
class TabularInline(_admin.TabularInline): pass
sys.modules['unfold.admin'].ModelAdmin = ModelAdmin
sys.modules['unfold.admin'].StackedInline = StackedInline
sys.modules['unfold.admin'].TabularInline = TabularInline

# Now bootstrap Django
from django.conf import settings
settings.INSTALLED_APPS = tuple(app for app in settings.INSTALLED_APPS if app not in ('unfold',))
django.setup()

# Patch wagtail API to avoid pages Union issue
try:
    import wagtail.api.v3.routers.pages as wp
    wp.page_models = list(wp.page_models) + [type(sys)('FakePage')]
except Exception:
    pass
