from django.urls import path

from plugins.learning import views
from plugins.learning.api import courses as courses_api

app_name = "learning"

urlpatterns = [
    # ── Learner surface ────────────────────────────────────────────────
    path("", views.catalog, name="catalog"),
    path("course/<slug:slug>/", views.course_detail, name="course"),
    path("course/<slug:slug>/watch/", views.course_watch, name="course_watch"),
    path(
        "course/<slug:slug>/lesson/<int:lesson_id>/",
        views.course_watch,
        name="course_watch_lesson",
    ),
    path("course/<slug:slug>/continue/", views.course_continue, name="course_continue"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/", views.profile_dashboard, name="profile"),
    # ── Teaching ───────────────────────────────────────────────────────
    path("teaching/", views.teaching_dashboard, name="teaching"),
    path(
        "course/<slug:slug>/edit-description/",
        views.edit_course_description,
        name="course_description_edit",
    ),
    # ── Lesson actions ─────────────────────────────────────────────────
    path("lesson/<int:lesson_id>/complete/", views.complete_lesson, name="complete_lesson"),
    path("lesson/<int:lesson_id>/navigate/", views.lesson_navigate, name="lesson_navigate"),
    path(
        "lesson/<int:lesson_id>/quizzes/<int:quiz_id>/submit/",
        views.submit_quiz,
        name="quiz_submit",
    ),
    # ── Enrollment ─────────────────────────────────────────────────────
    path("course/<slug:slug>/enroll/", views.enroll, name="enroll"),
    path("enrollment/list/", views.enrollment_list, name="enrollment_list"),
    path(
        "enrollment/<int:enrollment_id>/status/",
        views.enrollment_status_update,
        name="enrollment_status_update",
    ),
    path(
        "enrollment/form/<int:course_id>/",
        views.course_enrollment_form,
        name="course_enrollment_form",
    ),
    # ── Wishlist ───────────────────────────────────────────────────────
    path("course/<slug:slug>/wishlist/", views.toggle_wishlist, name="wishlist"),
    # ── Public API ─────────────────────────────────────────────────────
    path("api/courses/search/", courses_api.course_search_api, name="course_search_api"),
    path("api/courses/<slug:slug>/", courses_api.course_detail_api, name="course_detail_api"),
    path(
        "api/courses/recommendations/",
        views.course_recommendations_api,
        name="course_recommendations_api",
    ),
    # ── Schedule / Classes (LMS merge, PL-005) ─────────────────────────
    path("schedules/", views.schedule_list, name="schedule_list"),
    path("schedules/<int:pk>/", views.schedule_detail, name="schedule_detail"),
    path("schedules/today/", views.schedule_today, name="schedule_today"),
    path("schedules/ongoing/", views.schedule_ongoing, name="schedule_ongoing"),
    path("classes/", views.class_list, name="class_list"),
    path("classes/<int:pk>/", views.class_detail, name="class_detail"),
    path("classes/<int:pk>/claim/", views.class_claim_spot, name="class_claim_spot"),
    # ── Payments (LMS merge, PL-005) ───────────────────────────────────
    path(
        "enrollment/<int:enrollment_id>/payment/init/",
        views.initialize_payment,
        name="payment_initialize",
    ),
    path(
        "payment/<int:transaction_id>/verify/",
        views.verify_payment,
        name="payment_verify",
    ),
    path(
        "payment/<int:transaction_id>/status/",
        views.payment_status,
        name="payment_status",
    ),
    path("webhooks/stripe/", views.webhook_stripe, name="webhook_stripe"),
    path("webhooks/paypal/", views.webhook_paypal, name="webhook_paypal"),
    path("webhooks/paymo/", views.webhook_paymo, name="webhook_paymo"),
]
