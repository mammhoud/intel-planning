"""Legacy alias — consolidated in ``apps.learning.views.lessons``."""

from apps.learning.views.lessons import (  # noqa: F401
    CourseContinueView,
    CourseWatchView,
    LessonNavigationView,
)

__all__ = ["CourseContinueView", "CourseWatchView", "LessonNavigationView"]
