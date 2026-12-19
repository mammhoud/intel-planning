"""Unfold admin controls for people, workspaces, industries, teams and roles.

These models live in ``apps.domain`` (app label ``shared``) and already have
Wagtail snippets; this module adds the operator-facing Django admin surface so
staff can search/filter users, profiles, workspaces, companies/industries,
teams and team memberships from ``/django-admin/`` with the shared Operit theme.
"""

from __future__ import annotations

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import display

from apps.domain.contrib.models import Corporate
from apps.domain.handlers.models.manage_company import Department, Organization
from apps.domain.models import Person, Team, TeamMembership, Workspace


class WorkspaceInline(TabularInline):
    model = Workspace
    extra = 0
    fields = ("name", "module", "is_active")
    readonly_fields = ("name",)
    show_change_link = True


@admin.register(Corporate)
class CorporateAdmin(ModelAdmin):
    list_display = ["name", "industry", "website", "created_at", "workspace_count"]
    search_fields = ["name", "industry", "website"]
    readonly_fields = ["created_at"]
    inlines = [WorkspaceInline]

    @display(description=_("Workspaces"))
    def workspace_count(self, obj: Corporate) -> int:
        return obj.workspaces.count()


@admin.register(Organization)
class OrganizationAdmin(ModelAdmin):
    list_display = [
        "name",
        "company_type",
        "industry",
        "company_size",
        "country",
        "active_badge",
    ]
    list_filter = ["company_type", "industry", "company_size", "is_active"]
    search_fields = ["name", "legal_name", "website", "industry", "country"]
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ["created_at", "updated_at"]

    @display(description=_("Active"), label={True: "success", False: "warning"})
    def active_badge(self, obj: Organization) -> bool:
        return obj.is_active


@admin.register(Department)
class DepartmentAdmin(ModelAdmin):
    list_display = ["name", "code", "company", "function"]
    list_filter = ["function", "company"]
    search_fields = ["name", "code", "company__name"]
    autocomplete_fields = ["company", "parent_department"]


@admin.register(Workspace)
class WorkspaceAdmin(ModelAdmin):
    list_display = [
        "name",
        "module",
        "company",
        "creator_name",
        "active_badge",
        "updated_at",
    ]
    list_filter = ["module", "is_active", "company", "sites"]
    search_fields = [
        "name",
        "description",
        "creator_name",
        "creator__email",
        "creator__username",
        "company__name",
    ]
    autocomplete_fields = ["creator", "company"]
    filter_horizontal = ["sites"]
    readonly_fields = ["created_at", "updated_at"]

    @display(description=_("Active"), label={True: "success", False: "warning"})
    def active_badge(self, obj: Workspace) -> bool:
        return obj.is_active


@admin.register(Person)
class PersonAdmin(ModelAdmin):
    list_display = [
        "full_name",
        "email",
        "user",
        "profile_type",
        "industry",
        "status",
        "registered_badge",
    ]
    list_filter = ["profile_type", "status", "is_registered", "industry"]
    search_fields = [
        "full_name",
        "display_name",
        "email",
        "user__email",
        "user__username",
        "industry",
        "company",
        "job_title",
    ]
    autocomplete_fields = ["user"]
    readonly_fields = ["created_at", "updated_at"]

    @display(description=_("Registered"), label={True: "success", False: "warning"})
    def registered_badge(self, obj: Person) -> bool:
        return obj.is_registered


class TeamMembershipInline(TabularInline):
    model = TeamMembership
    extra = 0
    fields = ("person", "role", "status", "is_primary_team", "allocation_percentage")
    show_change_link = True


@admin.register(Team)
class TeamAdmin(ModelAdmin):
    list_display = [
        "name",
        "team_type",
        "status",
        "department",
        "leader",
        "active_badge",
    ]
    list_filter = ["team_type", "status", "is_active", "department"]
    search_fields = ["name", "short_name", "slug", "purpose"]
    autocomplete_fields = ["department", "leader", "deputy_leader"]
    inlines = [TeamMembershipInline]
    readonly_fields = ["created_at", "updated_at"]

    @display(description=_("Active"), label={True: "success", False: "warning"})
    def active_badge(self, obj: Team) -> bool:
        return obj.is_active


@admin.register(TeamMembership)
class TeamMembershipAdmin(ModelAdmin):
    list_display = [
        "person",
        "team",
        "role",
        "status",
        "is_primary_team",
        "allocation_percentage",
        "date_joined",
    ]
    list_filter = ["role", "status", "is_primary_team", "team"]
    search_fields = [
        "person__email",
        "person__username",
        "team__name",
        "responsibilities",
        "notes",
    ]
    autocomplete_fields = ["person", "team"]
    readonly_fields = ["created_at", "updated_at"]