"""CourseService — reconstructed from the call sites in lesson/course views.

The original service module is missing (``management/services/`` was an empty
package). The methods below match how ``apps.learning.views.lessons`` and
``apps.learning.site.courses`` use ``CourseService``.
"""

from __future__ import annotations

import logging

from django.db.models import Count, Prefetch

logger = logging.getLogger(__name__)


class CourseService:
    """Read/write helpers around the LMS course catalog."""

    # ── catalog reads ────────────────────────────────────────────
    @staticmethod
    def get_course_by_slug(slug: str, use_cache: bool = True, include_details: bool = False):
        """Fetch a published course by slug (optional detail prefetching)."""
        from apps.learning.models import Course

        qs = Course.objects.all()
        course = qs.filter(slug=slug).first() or qs.filter(slug=slug, is_active=True).first()
        if course is None and include_details:
            course = qs.filter(slug=slug).first()
        if course is None:
            return None

        if include_details:
            course.modules  # noqa: B018 — populated by the FK reverse
        return course

    @staticmethod
    def get_published_courses_cached(filters: dict | None = None, **kwargs):
        """Published courses matching ``filters``, with cache metadata.

        ``filters`` accepts the storefront vocabulary — including ``search``,
        which also matches the categories/tags titles (the original service
        resolved the category M2M by title).
        """
        from apps.learning.models import Course

        filters = dict(filters or {})
        result = Course.get_cached_search_results(
            query=filters.pop("search", "") or "",
            filters=filters,
            page=kwargs.get("page", 1),
            per_page=kwargs.get("per_page", 100),
        )
        return {
            "courses": result["courses"],
            "total_count": result["total_count"],
            "page_obj": result["page_obj"],
            "from_cache": result["from_cache"],
        }

    @staticmethod
    def get_lesson_by_id(lesson_id):
        """Fetch a lesson by pk."""
        from apps.learning.models import Lesson

        return Lesson.objects.filter(pk=lesson_id).first()

    @staticmethod
    def get_next_lesson(lesson, use_cache: bool = True):
        """Next lesson in the parent module ordering."""
        if lesson is None:
            return None
        module = getattr(lesson, "module", None)
        if module is None:
            return None
        return (
            module.lessons.filter(is_active=True, order__gt=lesson.order)
            .order_by("order")
            .first()
        )

    @staticmethod
    def get_previous_lesson(lesson, use_cache: bool = True):
        """Previous lesson in the parent module ordering."""
        if lesson is None:
            return None
        module = getattr(lesson, "module", None)
        if module is None:
            return None
        return (
            module.lessons.filter(is_active=True, order__lt=lesson.order)
            .order_by("-order")
            .first()
        )

    # ── user dashboard / enrollment ──────────────────────────────
    @staticmethod
    def get_user_course_dashboard(user):
        """Aggregated enrollment dashboard for a user."""
        from apps.learning.models import Enrollment

        enrollments = Enrollment.objects.filter(student=user, is_active=True)
        return {
            "enrollments": enrollments,
            "active_count": enrollments.filter(status="active").count(),
            "completed_count": enrollments.filter(status="completed").count(),
        }

    @staticmethod
    def enroll_user_in_course(user, course, **kwargs):
        """Enroll (or reactivate) ``user`` in ``course``.

        Returns ``(success, message, enrollment)`` as expected by
        ``apps.learning.site.courses``.
        """
        from apps.learning.models import Enrollment

        if course is None:
            return False, "Course not found.", None
        enrollment = Enrollment.objects.filter(student=user, course=course).first()
        if enrollment is not None:
            enrollment.is_active = True
            enrollment.status = "active"
            enrollment.save(update_fields=["is_active", "status"])
            return True, "Already enrolled — enrollment reactivated.", enrollment

        enrollment = Enrollment.objects.create(student=user, course=course)
        return True, "Enrolled successfully.", enrollment
