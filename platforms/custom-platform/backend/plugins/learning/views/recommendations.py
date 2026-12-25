"""ML-powered course recommendations for the signed-in learner.

Two signals, combined into one ranked list:

* **Content-based** — courses sharing tags or specializations with the user's
  wishlisted courses (+2 per matching tag, +2 per matching specialization).
* **Collaborative** — courses wishlisted by other learners who wishlisted the
  same courses as this user (+1 per similar user).

Already-wishlisted and already-enrolled courses are excluded. Unauthenticated
users receive the newest published courses as a fallback.

Endpoint: ``GET /learning/api/courses/recommendations/``
"""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from plugins.learning.models import Course, Wishlist
from plugins.learning.schemas.course import course_to_dict

_USER = get_user_model()


@require_GET
def course_recommendations_api(request):
    """Recommend courses for the current learner.

    Public (no auth required) — unauthenticated visitors get the newest
    published courses. Signed-in learners get a blended content-based +
    collaborative ranking.
    """
    user = request.user
    limit = min(int(request.GET.get("limit", 10)), 50)

    published = Course.objects.filter(is_published=True)

    if not user.is_authenticated:
        results = published.order_by("-created_at")[:limit]
        return JsonResponse(
            {
                "results": [course_to_dict(c) for c in results],
                "count": len(results),
                "strategy": "newest_published",
            }
        )

    # ── Content-based signal: tags + specializations of wishlisted courses ──
    wishlisted = Wishlist.objects.filter(user=user).select_related("course")
    wishlisted_courses = [w.course for w in wishlisted]
    wishlisted_ids = {c.id for c in wishlisted_courses}

    tag_ids = set()
    spec_ids = set()
    for course in wishlisted_courses:
        tag_ids.update(course.tags.values_list("id", flat=True))
        spec_ids.update(course.specializations.filter(is_active=True).values_list("id", flat=True))

    # ── Collaborative signal: courses wishlisted by similar users ──
    similar_user_ids = set()
    if wishlisted_courses:
        similar_user_ids = set(
            Wishlist.objects.filter(course__in=wishlisted_courses)
            .exclude(user=user)
            .values_list("user_id", flat=True)
        )

    # ── Candidate pool: published, not wishlisted, not enrolled ──
    enrolled_ids = set()
    from plugins.learning.models.enrollment import Enrollment

    enrolled_ids = set(
        Enrollment.objects.filter(user=user).values_list("course_id", flat=True)
    )

    candidates = published.exclude(id__in=wishlisted_ids | enrolled_ids)

    # ── Score each candidate ──
    scored = []
    for course in candidates:
        score = 0
        course_tag_ids = set(course.tags.values_list("id", flat=True))
        course_spec_ids = set(
            course.specializations.filter(is_active=True).values_list("id", flat=True)
        )
        score += 2 * len(tag_ids & course_tag_ids)
        score += 2 * len(spec_ids & course_spec_ids)

        # Collaborative boost: how many similar users wishlisted this course
        if similar_user_ids:
            score += Wishlist.objects.filter(
                user_id__in=similar_user_ids, course=course
            ).count()

        # Small recency boost so fresh content still surfaces
        score += course.created_at.year - 2020

        if score > 0:
            scored.append((score, course))

    scored.sort(key=lambda item: (-item[0], -item[1].created_at.toordinal()))
    results = [course for _, course in scored[:limit]]

    # Fallback: newest published courses when no scored results
    if not results:
        results = published.exclude(id__in=wishlisted_ids | enrolled_ids).order_by(
            "-created_at"
        )[:limit]
        strategy = "newest_published"
    else:
        strategy = "content_collaborative"

    return JsonResponse(
        {
            "results": [course_to_dict(c) for c in results],
            "count": len(results),
            "strategy": strategy,
        }
    )
