"""Teaching dashboard and teacher course-description editing."""

from __future__ import annotations

from django.http import HttpResponse, HttpResponseForbidden, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods

from core.permissions import can
from plugins.learning.forms.course import CourseDescriptionForm
from plugins.learning.models import Course

from .common import _is_htmx, learning_login_required


def can_manage_course(user, course: Course) -> bool:
    """Course instructors and course managers may edit a course description."""
    if not getattr(user, "is_authenticated", False):
        return False
    return course.instructor_id == user.id or can(user, "course.manage")


@learning_login_required
@require_GET
def teaching_dashboard(request):
    if can(request.user, "course.manage"):
        courses = Course.objects.all().select_related("instructor").order_by("title")
    else:
        courses = (
            Course.objects.filter(instructor=request.user)
            .select_related("instructor")
            .order_by("title")
        )
    return render(
        request,
        "learning/teaching.html",
        {
            "courses": courses,
            "can_manage_all": can(request.user, "course.manage"),
        },
    )


@learning_login_required
@require_http_methods(["GET", "POST"])
def edit_course_description(request, slug):
    course = get_object_or_404(Course.objects.all(), slug=slug)
    if not can_manage_course(request.user, course):
        return HttpResponseForbidden("Course management required.")

    if request.method == "POST":
        form = CourseDescriptionForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            destination = reverse("learning:course", kwargs={"slug": course.slug})
            if _is_htmx(request):
                response = HttpResponse(status=204)
                response["HX-Redirect"] = destination
                return response
            return HttpResponseRedirect(destination)
    else:
        form = CourseDescriptionForm(instance=course)

    return render(
        request,
        "learning/course_description_form.html",
        {"course": course, "form": form},
    )