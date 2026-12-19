"""Unfold admin for the learning plugin: courses, lessons, quizzes and enrollments.

The Wagtail snippets (`wagtail_hooks.py`) own the editorial view of the same
models; this module adds the operator surface under `/django-admin/` with the
shared Operit theme (Unfold).
"""

from __future__ import annotations

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import display

from .models import (
    Certificate,
    Course,
    CourseEnrollmentLead,
    CourseTag,
    Enrollment,
    Lesson,
    LessonResource,
    Module,
    Quiz,
    QuizChoice,
    QuizQuestion,
    Review,
    Specialization,
)


class LessonResourceInline(TabularInline):
    model = LessonResource
    extra = 0
    fields = ("title", "resource_type", "url", "file")


class LessonInline(TabularInline):
    model = Lesson
    extra = 0
    fields = ("title", "order", "duration_minutes", "is_preview", "is_active")
    show_change_link = True


@admin.register(CourseTag)
class CourseTagAdmin(ModelAdmin):
    list_display = ["name", "slug"]
    search_fields = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Specialization)
class SpecializationAdmin(ModelAdmin):
    list_display = ["title", "slug", "is_active", "order"]
    list_filter = ["is_active"]
    search_fields = ["title", "slug", "description"]
    prepopulated_fields = {"slug": ("title",)}
    list_editable = ["order", "is_active"]


@admin.register(Module)
class ModuleAdmin(ModelAdmin):
    list_display = ["title", "course", "order", "lessons_count"]
    list_filter = ["course"]
    search_fields = ["title", "description", "course__title"]
    autocomplete_fields = ["course"]
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(ModelAdmin):
    list_display = [
        "title",
        "module",
        "order",
        "duration_minutes",
        "video_provider",
        "video_duration_seconds",
        "is_preview",
        "is_active",
    ]
    list_filter = ["is_active", "is_preview", "video_provider", "module__course"]
    search_fields = ["title", "description", "module__title", "module__course__title"]
    autocomplete_fields = ["module"]
    list_editable = ["order", "is_active"]
    inlines = [LessonResourceInline]
    fieldsets = (
        (_("Identity"), {"fields": ("module", "title", "description", "content")}),
        (
            _("Video"),
            {
                "fields": (
                    "video_url",
                    "video_provider",
                    "video_duration_seconds",
                    "video_transcript",
                ),
                "description": _(
                    "Attach the lesson video; provider `auto` detects YouTube/Vimeo "
                    "and falls back to an HTML5 <video> URL."
                ),
            },
        ),
        (_("Delivery"), {"fields": ("duration_minutes", "is_preview", "is_active", "order")}),
    )


@admin.register(Course)
class CourseAdmin(ModelAdmin):
    list_display = [
        "title",
        "difficulty_badge",
        "language",
        "duration_hours",
        "price",
        "publish_badge",
        "featured_badge",
        "enrollments_count",
    ]
    list_filter = [
        "is_published",
        "is_featured",
        "difficulty",
        "language",
        "has_certificate",
    ]
    search_fields = ["title", "slug", "short_description", "description"]
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ["instructor", "specializations", "tags"]
    filter_horizontal = ["specializations", "tags"]
    date_hierarchy = "created_at"
    fieldsets = (
        (_("Identity"), {"fields": ("title", "slug", "short_description", "image")}),
        (_("Content"), {"fields": ("description", "objectives", "requirements", "target_audience")}),
        (
            _("Classification"),
            {"fields": ("difficulty", "language", "duration_hours", "specializations", "tags", "instructor")},
        ),
        (
            _("Delivery"),
            {"fields": ("youtube_channel_url", "youtube_channel_name", "price", "has_certificate")},
        ),
        (_("Visibility"), {"fields": ("is_published", "is_featured", "created_at", "updated_at")}),
    )
    readonly_fields = ["created_at", "updated_at"]

    @display(
        description=_("Level"),
        label={"beginner": "info", "intermediate": "warning", "advanced": "danger"},
    )
    def difficulty_badge(self, obj: Course):
        return (obj.difficulty, obj.get_difficulty_display())

    @display(description=_("Published"), label={True: "success", False: "warning"})
    def publish_badge(self, obj: Course) -> bool:
        return obj.is_published

    @display(description=_("Featured"), label={True: "primary", False: "warning"})
    def featured_badge(self, obj: Course) -> bool:
        return obj.is_featured

    @display(description=_("Enrollments"), ordering="enrollments_count")
    def enrollments_count(self, obj: Course) -> int:
        return obj.enrollments.count()


class QuizQuestionInline(TabularInline):
    model = QuizQuestion
    extra = 0
    fields = (
        "order",
        "question_type",
        "question_text",
        "hint",
        "expected_answer",
        "case_sensitive",
        "points",
        "is_active",
    )
    show_change_link = True


class QuizChoiceInline(TabularInline):
    model = QuizChoice
    extra = 0
    fields = ("choice_text", "is_correct", "order")


@admin.register(Quiz)
class QuizAdmin(ModelAdmin):
    list_display = [
        "title",
        "lesson",
        "video_moment_label",
        "video_trigger",
        "passing_score",
        "time_limit",
        "max_attempts",
        "max_attempts_per_day",
        "is_active",
        "attempts_count",
    ]
    list_filter = ["is_active", "video_trigger", "lesson__module__course"]
    search_fields = ["title", "description", "lesson__title"]
    autocomplete_fields = ["lesson"]
    inlines = [QuizQuestionInline]
    fieldsets = (
        (_("Identity"), {"fields": ("lesson", "title", "description")}),
        (
            _("Video moment"),
            {
                "fields": (
                    "video_moment_seconds",
                    "video_trigger",
                    "auto_pause",
                    "allow_skip",
                    "show_marker",
                    "require_correct_to_continue",
                ),
                "description": _(
                    "When the quiz is offered during the lesson video, and what "
                    "the player does at that moment."
                ),
            },
        ),
        (
            _("Grading"),
            {
                "fields": (
                    "passing_score",
                    "time_limit",
                    "max_attempts",
                    "max_attempts_per_day",
                    "show_correct_answers",
                    "show_explanation",
                    "shuffle_questions",
                ),
                "description": _(
                    "`max_attempts_per_day` caps attempts per learner in a rolling "
                    "24h window (0 = unlimited); the API answers 429 + Retry-After."
                ),
            },
        ),
        (_("Visibility"), {"fields": ("is_active",)}),
    )

    @display(description=_("Moment"))
    def video_moment_label(self, obj: Quiz):
        return f"{obj.video_moment_seconds}s"

    @display(description=_("Attempts"))
    def attempts_count(self, obj: Quiz):
        return obj.attempts.count()


@admin.register(Enrollment)
class EnrollmentAdmin(ModelAdmin):
    list_display = [
        "user",
        "course",
        "status",
        "progress",
        "amount_paid",
        "enrolled_at",
        "completed_at",
    ]
    list_filter = ["status", "course", "enrolled_at"]
    search_fields = ["user__email", "user__username", "course__title"]
    autocomplete_fields = ["user", "course"]
    readonly_fields = ["enrolled_at", "completed_at"]
    date_hierarchy = "enrolled_at"


@admin.register(Review)
class ReviewAdmin(ModelAdmin):
    list_display = ["course", "user", "rating", "is_published", "created_at"]
    list_filter = ["is_published", "rating", "course"]
    search_fields = ["course__title", "user__email", "body"]
    autocomplete_fields = ["course", "user"]
    readonly_fields = ["created_at"]


@admin.register(Certificate)
class CertificateAdmin(ModelAdmin):
    list_display = ["certificate_id", "user", "course", "issued_at"]
    list_filter = ["course", "issued_at"]
    search_fields = ["certificate_id", "user__email", "course__title"]
    autocomplete_fields = ["user", "course"]
    readonly_fields = ["issued_at"]


@admin.register(CourseEnrollmentLead)
class CourseEnrollmentLeadAdmin(ModelAdmin):
    list_display = ["course", "email", "full_name", "status", "created_at"]
    list_filter = ["status", "course", "created_at"]
    search_fields = ["email", "full_name", "phone", "course__title"]
    autocomplete_fields = ["course"]
    readonly_fields = ["created_at"]