"""Views for Schedule and Classes — merged from Operit LMS (PL-005)."""

from __future__ import annotations

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from plugins.learning.models import Classes, Schedule

from .common import _hx_or_json, learning_login_required


@login_required
@require_GET
def schedule_list(request):
    """List schedules — instructor view of all schedules, learner view of active ones."""
    if request.user.is_staff:
        schedules = Schedule.objects.all().order_by("-start_date", "start_time")
    else:
        schedules = Schedule.objects.filter(is_active=True).order_by("start_date", "start_time")
    return render(request, "learning/schedule_list.html", {"schedules": schedules})


@login_required
@require_GET
def schedule_detail(request, pk):
    """Schedule detail with its associated class instance."""
    schedule = get_object_or_404(Schedule, pk=pk)
    class_instance = schedule.class_instance if hasattr(schedule, "class_instance") else None
    return render(
        request,
        "learning/schedule_detail.html",
        {"schedule": schedule, "class_instance": class_instance},
    )


@login_required
@require_GET
def schedule_today(request):
    """Today's active schedules."""
    schedules = Schedule.get_todays_sessions()
    return render(request, "learning/schedule_today.html", {"schedules": schedules})


@login_required
@require_GET
def schedule_ongoing(request):
    """Currently ongoing sessions."""
    schedules = Schedule.get_ongoing_sessions()
    return render(
        request,
        "learning/schedule_ongoing.html",
        {"schedules": schedules, "now": timezone.now()},
    )


@login_required
@require_GET
def class_detail(request, pk):
    """Class detail page."""
    class_instance = get_object_or_404(Classes.objects.select_related("course", "module"), pk=pk)
    return render(request, "learning/class_detail.html", {"class_instance": class_instance})


@login_required
@require_GET
def class_list(request):
    """List classes, optionally filtered by course."""
    course_id = request.GET.get("course")
    if course_id:
        classes = Classes.objects.filter(course_id=course_id).select_related("course", "module")
    else:
        classes = Classes.objects.all().select_related("course", "module")
    return render(request, "learning/class_list.html", {"classes": classes, "course_id": course_id})


@login_required
@require_POST
def class_claim_spot(request, pk):
    """Learner claims a spot in a class (registration)."""
    class_instance = get_object_or_404(Classes, pk=pk)
    if not class_instance.can_register():
        return JsonResponse({"error": "Registration not available"}, status=400)
    return JsonResponse(
        {
            "ok": True,
            "message": "Spot claimed",
            "available_spots": class_instance.available_spots,
        }
    )
