from django.contrib import admin
from .models import Research, Comment, Vote, Badge, ResearchBadge, Application, ApplicationReview, ResearchCategory, ResearchTag, ResearchViewLog


@admin.register(Research)
class ResearchAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "status", "visibility", "featured", "total_votes", "total_comments", "published_at", "author_profile"]
    list_filter = ["status", "visibility", "category", "featured", "created_at", "published_at"]
    search_fields = ["title", "slug", "abstract", "authors"]
    readonly_fields = ["total_views", "total_votes", "total_comments", "created_at", "updated_at", "moderated_at", "moderation_note"]
    date_hierarchy = "published_at"
    ordering = ["-published_at", "-created_at"]
    list_per_page = 25
    prepopulated_fields = {"slug": ["title"]}
    fieldsets = (
        (None, {"fields": ("title", "slug", "category", "authors", "excerpt", "abstract", "body", "cover_image")}),
        ("Status", {"fields": ("status", "visibility", "featured", "read_time")}),
        ("Voting & Engagement", {"fields": ("total_views", "total_votes", "total_comments")}),
        ("Moderation", {"fields": ("moderated_at", "moderation_note", "published_at")}),
        ("Dates", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )
    actions = ["make_published", "make_draft", "make_rejected"]

    def make_published(self, request, queryset):
        queryset.update(status="published", moderated_at=admin.models.datetime.now(), moderation_note="Approved by admin")
    make_published.short_description = "Mark selected research as published"

    def make_draft(self, request, queryset):
        queryset.update(status="draft", moderation_note="Reverted to draft")
    make_draft.short_description = "Mark selected research as draft"

    def make_rejected(self, request, queryset):
        queryset.update(status="rejected", moderation_note="Rejected by admin")
    make_rejected.short_description = "Mark selected research as rejected"


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ["research", "author_name", "content_preview", "status", "total_votes", "created_at", "moderated_by"]
    list_filter = ["status", "research__category"]
    search_fields = ["content", "author_name", "author_email"]
    readonly_fields = ["total_votes", "created_at", "updated_at", "moderation_note"]
    date_hierarchy = "created_at"
    ordering = ["-created_at"]
    list_per_page = 25
    actions = ["approve_comments", "reject_comments", "hide_comments"]

    def content_preview(self, obj):
        return obj.content[:60] + "..." if len(obj.content) > 60 else obj.content
    content_preview.short_description = "Preview"

    def approve_comments(self, request, queryset):
        queryset.update(status="approved", moderated_by=request.user)
    approve_comments.short_description = "Approve selected comments"

    def reject_comments(self, request, queryset):
        queryset.update(status="rejected", moderated_by=request.user)
    reject_comments.short_description = "Reject selected comments"

    def hide_comments(self, request, queryset):
        queryset.update(status="hidden", moderated_by=request.user)
    hide_comments.short_description = "Hide selected comments"


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ["research", "user", "vote", "created_at"]
    list_filter = ["vote", "created_at"]
    ordering = ["-created_at"]
    list_per_page = 50


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "badge_type", "color", "active", "show_on_profile"]
    list_filter = ["badge_type", "active", "show_on_profile"]
    search_fields = ["name", "slug", "description"]
    ordering = ["name"]
    list_per_page = 25


@admin.register(ResearchBadge)
class ResearchBadgeAdmin(admin.ModelAdmin):
    list_display = ["user", "badge", "awarded_at", "reason"]
    list_filter = ["badge", "awarded_at"]
    search_fields = ["user__username", "reason"]
    ordering = ["-awarded_at"]
    list_per_page = 50


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ["title", "user", "role", "category", "status", "created_at", "reviewed_at"]
    list_filter = ["status", "role", "category", "created_at", "reviewed_at"]
    search_fields = ["title", "user__username", "contact_email", "affiliations"]
    readonly_fields = ["created_at", "updated_at", "reviewed_at", "review_note"]
    ordering = ["-created_at"]
    list_per_page = 25
    fieldsets = (
        (None, {"fields": ("title", "user", "role", "category", "contact_email", "affiliations", "portfolio_url")}),
        ("Content", {"fields": ("summary", "description")}),
        ("Experience", {"fields": ("experience_years", "publications_count")}),
        ("Status", {"fields": ("status", "review_note", "reviewed_by")}),
        ("Dates", {"fields": ("created_at", "updated_at", "reviewed_at"), "classes": ("collapse",)}),
    )
    actions = ["approve_applications", "reject_applications"]

    def approve_applications(self, request, queryset):
        queryset.update(status="approved", reviewed_by=request.user, reviewed_at=admin.models.datetime.now())
    approve_applications.short_description = "Approve selected applications"

    def reject_applications(self, request, queryset):
        queryset.update(status="rejected", reviewed_by=request.user, reviewed_at=admin.models.datetime.now())
    reject_applications.short_description = "Reject selected applications"


@admin.register(ApplicationReview)
class ApplicationReviewAdmin(admin.ModelAdmin):
    list_display = ["application", "reviewer", "rating", "recommendation", "created_at"]
    list_filter = ["recommendation", "rating"]
    ordering = ["-created_at"]
    list_per_page = 50


@admin.register(ResearchCategory)
class ResearchCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "color", "active", "order"]
    list_filter = ["active"]
    search_fields = ["name", "slug"]
    ordering = ["order"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(ResearchTag)
class ResearchTagAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    search_fields = ["name", "slug"]
    ordering = ["name"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(ResearchViewLog)
class ResearchViewLogAdmin(admin.ModelAdmin):
    list_display = ["research", "user", "ip_address", "viewed_at"]
    list_filter = ["viewed_at", "research__category"]
    ordering = ["-viewed_at"]
    list_per_page = 50
