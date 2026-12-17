"""Tag library shim — exposes ``components`` for installed apps.

``apps.pages`` (which owns ``templatetags/``) cannot be registered: its ``pages``
label is already taken by ``apps.pages.pages``, so Django never discovers
``apps/pages/templatetags/components.py`` and ``{% load components %}`` fails.

This module re-registers the same library from an app that *is* installed
(``apps.content``) so the shared django-fusion component tags keep resolving.
"""
from importlib import import_module

try:
    _mod = import_module("django_fusion.comp.templatetags.components")
    register = _mod.register
except Exception:  # pragma: no cover - fallback to empty register
    from django import template

    register = template.Library()
