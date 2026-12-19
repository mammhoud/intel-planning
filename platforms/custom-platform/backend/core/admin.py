"""Unfold admin controls for shared core infrastructure."""

from __future__ import annotations

from django.contrib import admin
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin
from unfold.decorators import action

from .models import PluginState


@admin.register(PluginState)
class PluginStateAdmin(ModelAdmin):
    list_display = ["plugin_name", "enabled", "updated_at"]
    list_filter = ["enabled"]
    search_fields = ["plugin_name"]
    readonly_fields = ["updated_at"]
    actions = ["enable_plugins", "disable_plugins"]

    @action(description=_("Enable selected plugins"))
    def enable_plugins(self, request, queryset):
        updated = queryset.update(enabled=True)
        self.message_user(request, f"Enabled {updated} plugin(s).")

    @action(description=_("Disable selected plugins"))
    def disable_plugins(self, request, queryset):
        updated = queryset.update(enabled=False)
        self.message_user(request, f"Disabled {updated} plugin(s).")


# Replace Django's auto-registered Group admin with an Unfold-styled one so
# role groups (Author/Editor/Moderator) are manageable from the same panel.
if Group in admin.site._registry:
    admin.site.unregister(Group)


@admin.register(Group)
class RoleGroupAdmin(ModelAdmin):
    list_display = ["name", "member_count"]
    search_fields = ["name"]
    filter_horizontal = ["permissions"]

    @admin.display(description=_("members"))
    def member_count(self, obj) -> int:
        return obj.user_set.count()