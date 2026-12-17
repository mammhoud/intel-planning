"""Legacy alias — consolidated in ``apps.learning.views.courses``."""

from apps.learning.views.courses import (  # noqa: F401
    CourseSearchAPIView,
    FrontCourseDetailView,
    course_enrollment_create,
    course_enrollment_form,
    course_wishlist_toggle,
)

__all__ = [
    "CourseSearchAPIView",
    "FrontCourseDetailView",
    "course_enrollment_create",
    "course_enrollment_form",
    "course_wishlist_toggle",
]
