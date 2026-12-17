"""Cached course detail/search helpers for the LMS.

The ``Course`` model source was reconstructed from its migrations, which kept
the fields but lost the caching helpers the views and managers call
(``get_course_details``, ``get_course_modules``, ``get_cached_search_results``,
``get_cached_course``). They live here as a mixin so the model keeps its
migration-derived field definition intact.

All helpers are cache-tolerant: a cache backend failure degrades to a direct
query instead of a 500.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, Iterable, List, Optional

from django.core.cache import cache
from django.core.paginator import Paginator
from django.db.models import Q

logger = logging.getLogger(__name__)

CACHE_PREFIX = "course"
DETAIL_TIMEOUT = 900  # 15 minutes
SEARCH_TIMEOUT = 300  # 5 minutes

_PRICE_RANGES = {
    "free": (0, 0),
    "under-100": (0, 100),
    "100-500": (100, 500),
    "over-500": (500, None),
}


def _safe_cache_get(key: str) -> Any:
    try:
        return cache.get(key)
    except Exception:  # pragma: no cover - cache backend down
        logger.warning("cache get failed for %s", key, exc_info=True)
        return None


def _safe_cache_set(key: str, value: Any, timeout: int) -> None:
    try:
        cache.set(key, value, timeout)
    except Exception:  # pragma: no cover - cache backend down
        logger.warning("cache set failed for %s", key, exc_info=True)


class CourseCachingMixin:
    """Cache-aware reads used by the storefront views and managers."""

    # ── Keys ────────────────────────────────────────────────────────────
    @classmethod
    def _detail_key(cls, slug: str) -> str:
        return f"{CACHE_PREFIX}:detail:{slug}"

    @classmethod
    def _search_key(cls, query: str, filters: Dict[str, Any], page, per_page) -> str:
        materialised = ",".join(f"{k}={filters[k]!r}" for k in sorted(filters))
        return f"{CACHE_PREFIX}:search:{query}:{materialised}:{page}:{per_page}"

    # ── Detail ──────────────────────────────────────────────────────────
    @classmethod
    def get_cached_course(cls, slug: str):
        """Return the published course for *slug*, caching the model instance."""
        key = cls._detail_key(slug)
        cached = _safe_cache_get(key)
        if cached is not None:
            return cached
        course = cls.objects.filter(slug=slug, is_published=True).first()
        if course is not None:
            _safe_cache_set(key, course, DETAIL_TIMEOUT)
        return course

    @classmethod
    def get_course_modules(cls, course) -> List[Any]:
        """Ordered modules of *course* with their active lessons prefetched."""
        if course is None:
            return []
        return list(
            course.modules.order_by("order").prefetch_related("lessons")
        )

    @classmethod
    def get_course_details(cls, slug: str) -> Optional[Dict[str, Any]]:
        """Full detail context for a course page, or ``None`` on a cache miss."""
        key = cls._detail_key(slug) + ":context"
        cached = _safe_cache_get(key)
        if cached is not None:
            return cached

        course = cls.get_cached_course(slug)
        if course is None:
            return None

        details = {
            "course": course,
            "course_description": course.description,
            "course_modules": cls.get_course_modules(course),
            "instructor": course.instructor if course.instructor_id else None,
        }
        _safe_cache_set(key, details, DETAIL_TIMEOUT)
        return details

    # ── Search ──────────────────────────────────────────────────────────
    @classmethod
    def apply_filters(cls, queryset, filters: Optional[Dict[str, Any]] = None):
        """Apply the storefront filter vocabulary to a ``Course`` queryset."""
        filters = filters or {}

        if search := (filters.get("search") or "").strip():
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(short_description__icontains=search)
                | Q(description__icontains=search)
                | Q(categories__title__icontains=search)
                | Q(tags__name__icontains=search)
            )

        if language := filters.get("language"):
            queryset = queryset.filter(language=language)
        if difficulty := filters.get("difficulty"):
            queryset = queryset.filter(difficulty_level=difficulty)
        if instructor := filters.get("instructor"):
            queryset = queryset.filter(instructor__username=instructor)
        if category := filters.get("category"):
            queryset = queryset.filter(categories__slug=category)
        if specialization := filters.get("specialization"):
            queryset = queryset.filter(specializations__slug=specialization)
        if filters.get("featured") is not None:
            queryset = queryset.filter(is_featured=bool(filters["featured"]))
        if filters.get("certificate") is not None:
            queryset = queryset.filter(has_certificate=bool(filters["certificate"]))
        if duration := filters.get("duration"):
            try:
                queryset = queryset.filter(duration__lte=int(duration))
            except (TypeError, ValueError):
                logger.debug("ignoring non-numeric duration filter %r", duration)

        price_range = filters.get("price_range") or filters.get("price")
        if price_range in _PRICE_RANGES:
            low, high = _PRICE_RANGES[price_range]
            queryset = queryset.filter(final_price__gte=low)
            if high is not None:
                queryset = queryset.filter(final_price__lte=high)

        # ``id__in`` and any other plain ORM lookups pass straight through.
        passthrough = {
            k: v
            for k, v in filters.items()
            if k
            not in {
                "search",
                "language",
                "difficulty",
                "instructor",
                "category",
                "specialization",
                "featured",
                "certificate",
                "duration",
                "price_range",
                "price",
            }
        }
        if passthrough:
            queryset = queryset.filter(**passthrough)

        return queryset.distinct()

    @classmethod
    def get_cached_search_results(
        cls,
        query: str = "",
        filters: Optional[Dict[str, Any]] = None,
        page: Any = 1,
        per_page: int = 12,
    ) -> Dict[str, Any]:
        """Paginated published-course search results with cache metadata."""
        filters = dict(filters or {})
        if query:
            filters["search"] = query

        key = cls._search_key(query, filters, page, per_page)
        cached = _safe_cache_get(key)
        if cached is not None:
            cached["from_cache"] = True
            return cached

        queryset = cls.apply_filters(
            cls.objects.filter(is_published=True, is_active=True), filters
        )
        paginator = Paginator(queryset, per_page)
        page_obj = paginator.get_page(page)

        result = {
            "courses": list(page_obj.object_list),
            "page_obj": page_obj,
            "paginator": paginator,
            "total_count": paginator.count,
            "from_cache": False,
        }
        _safe_cache_set(key, result, SEARCH_TIMEOUT)
        return result


def course_list_payload(courses: Iterable[Any], total: int, from_cache: bool = False) -> Dict[str, Any]:
    """Small helper for services that only need the list/total shape."""
    courses = list(courses)
    return {
        "courses": courses,
        "total_count": total if total is not None else len(courses),
        "from_cache": from_cache,
    }
