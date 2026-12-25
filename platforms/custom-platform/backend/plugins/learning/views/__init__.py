"""Learning views — split by domain, mirroring the Custom Platforms learning app.

The flat ``views.py`` was split into this package. Everything is re-exported
here so existing imports (``from plugins.learning.views import catalog`` and
``from plugins.learning import views``) keep resolving unchanged.
"""
from .common import (
    _hx_or_json,
    _is_htmx,
    _login_response,
    learning_login_required,
)
from .courses import catalog, course_detail
from .enrollment import (
    course_enrollment_form,
    enroll,
    enrollment_list,
    enrollment_status_update,
)
from .lessons import complete_lesson, course_continue, course_watch, lesson_navigate
from .payments import (
    initialize_payment,
    payment_status,
    verify_payment,
    webhook_paymo,
    webhook_paypal,
    webhook_stripe,
)
from .profile import dashboard, profile_dashboard
from .quizzes import submit_quiz
from .recommendations import course_recommendations_api
from .schedule import (
    class_claim_spot,
    class_detail,
    class_list,
    schedule_detail,
    schedule_list,
    schedule_ongoing,
    schedule_today,
)
from .teaching import edit_course_description, teaching_dashboard
from .wishlist import toggle_wishlist

__all__ = [
    # helpers
    "_hx_or_json",
    "_is_htmx",
    "_login_response",
    "learning_login_required",
    # courses
    "catalog",
    "course_detail",
    # lessons
    "complete_lesson",
    "course_continue",
    "course_watch",
    "lesson_navigate",
    # enrollment
    "course_enrollment_form",
    "enroll",
    "enrollment_list",
    "enrollment_status_update",
    # payments
    "initialize_payment",
    "payment_status",
    "verify_payment",
    "webhook_stripe",
    "webhook_paypal",
    "webhook_paymo",
    # schedule / classes
    "schedule_list",
    "schedule_detail",
    "schedule_today",
    "schedule_ongoing",
    "class_detail",
    "class_list",
    "class_claim_spot",
    # profile
    "dashboard",
    "profile_dashboard",
    # quizzes
    "submit_quiz",
    # teaching
    "edit_course_description",
    "teaching_dashboard",
    # wishlist
    "toggle_wishlist",
]
