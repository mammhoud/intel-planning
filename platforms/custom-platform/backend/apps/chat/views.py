"""Chat views — inbox, conversation thread and HTMX message posting."""

from __future__ import annotations

import json
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import ValidationError
from django.http import (
    Http404,
    HttpResponse,
    HttpResponseForbidden,
    JsonResponse,
)
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from apps.domain.models import Workspace
from plugins.learning.management.services.enrollments import EnrollmentService
from plugins.learning.models import Course
from plugins.learning.views.common import _is_htmx

from . import services
from .models import Conversation


def chat_login_required(view):
    """Require sign-in; HTMX callers get the shared login-modal trigger."""

    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if _is_htmx(request):
                response = HttpResponse(status=401)
                response["HX-Trigger"] = json.dumps({"fusion:open-login": {}})
                return response
            return redirect_to_login(request.get_full_path())
        return view(request, *args, **kwargs)

    return wrapped


def _conversation_or_403(request, pk):
    conversation = get_object_or_404(
        Conversation.objects.select_related("course", "workspace", "created_by"), pk=pk
    )
    if not services.can_access(request.user, conversation):
        return conversation, HttpResponseForbidden(
            "You are not a participant in this conversation."
        )
    return conversation, None


@chat_login_required
@require_GET
def inbox(request):
    conversations = services.inbox_conversations(request.user)
    workspaces = Workspace.objects.filter(is_active=True).order_by("name")[:24]
    return render(
        request,
        "chat/inbox.html",
        {
            "conversations": conversations,
            "workspaces": workspaces,
            "unread_total": services.unread_count(request.user),
        },
    )


@chat_login_required
@require_GET
def inbox_unread(request):
    """Unread badge fragment — polled by the inbox and the site chrome."""
    return render(
        request,
        "chat/fragments/unread.html",
        {"unread_total": services.unread_count(request.user)},
    )


@chat_login_required
@require_POST
def upload_attachment(request, pk):
    """Store a file uploaded from the conversation composer (PL-135)."""
    conversation = get_object_or_404(Conversation, pk=pk)
    if not services.can_access(request.user, conversation):
        return HttpResponseForbidden("You are not a participant in this conversation.")
    uploaded = request.FILES.get("attachment")
    try:
        attachment = services.add_attachment(conversation, request.user, uploaded)
    except (ValidationError, PermissionError) as exc:
        message_text = (
            "; ".join(exc.messages) if isinstance(exc, ValidationError) else str(exc)
        )
        if _is_htmx(request):
            return render(
                request,
                "chat/fragments/upload_error.html",
                {"conversation": conversation, "error": message_text},
                status=400,
            )
        return JsonResponse({"error": message_text}, status=400)
    if _is_htmx(request):
        return render(
            request,
            "chat/fragments/attachment.html",
            {"conversation": conversation, "attachment": attachment},
        )
    return JsonResponse(
        {
            "id": attachment.pk,
            "original_name": attachment.original_name,
            "url": attachment.file.url,
            "content_type": attachment.content_type,
            "is_image": attachment.is_image,
        },
        status=201,
    )


@chat_login_required
@require_GET
def conversation_detail(request, pk):
    conversation, denied = _conversation_or_403(request, pk)
    if denied:
        return denied
    services.mark_read(conversation, request.user)
    return render(
        request,
        "chat/conversation.html",
        {
            "conversation": conversation,
            "messages": services.thread_messages(conversation),
            "unread_total": services.unread_count(request.user),
        },
    )


@chat_login_required
@require_GET
def conversation_messages(request, pk):
    """Message thread fragment — polled by the conversation page (PL-135)."""
    conversation, denied = _conversation_or_403(request, pk)
    if denied:
        return denied
    return render(
        request,
        "chat/fragments/message_list.html",
        {
            "conversation": conversation,
            "messages": services.thread_messages(conversation),
        },
    )


@chat_login_required
@require_GET
def conversation_messages_since(request, pk):
    """Incremental message fragment (PL-140 cursor fragment).

    Accepts ``?since=<message_id>`` and returns only messages newer than that
    ID. This avoids re-rendering the whole thread on every poll.
    """
    conversation, denied = _conversation_or_403(request, pk)
    if denied:
        return denied
    since_str = request.GET.get("since")
    since_id = int(since_str) if since_str and since_str.isdigit() else None
    return render(
        request,
        "chat/fragments/message_list.html",
        {
            "conversation": conversation,
            "messages": services.thread_messages_since(conversation, since_id),
        },
    )


@chat_login_required
@require_POST
def start_course_conversation(request, slug):
    course = get_object_or_404(Course.objects.published(), slug=slug)
    if course.instructor_id != request.user.id:
        enrollment = EnrollmentService.verified_enrollment(request.user, course)
        if enrollment is None or not enrollment.has_verified_payment:
            return HttpResponseForbidden(
                "Enrollment in this course is required to message the instructor."
            )
    conversation = services.course_conversation(course, request.user)
    if _is_htmx(request):
        response = HttpResponse(status=204)
        response["HX-Redirect"] = reverse("chat:conversation", kwargs={"pk": conversation.pk})
        return response
    return redirect("chat:conversation", pk=conversation.pk)


@chat_login_required
@require_POST
def start_workspace_conversation(request, workspace_id):
    workspace = get_object_or_404(Workspace, pk=workspace_id, is_active=True)
    conversation = services.workspace_conversation(workspace, request.user)
    if _is_htmx(request):
        response = HttpResponse(status=204)
        response["HX-Redirect"] = reverse("chat:conversation", kwargs={"pk": conversation.pk})
        return response
    return redirect("chat:conversation", pk=conversation.pk)


@chat_login_required
@require_POST
def send_message(request, pk):
    conversation, denied = _conversation_or_403(request, pk)
    if denied:
        return denied
    body = request.POST.get("body", "")
    try:
        message = services.post_message(conversation, request.user, body)
        services.attach_to_message_for_request(request, conversation, message)
    except (ValidationError, PermissionError) as exc:
        message_text = (
            "; ".join(exc.messages) if isinstance(exc, ValidationError) else str(exc)
        )
        if _is_htmx(request):
            return render(
                request,
                "chat/fragments/message_form.html",
                {"conversation": conversation, "error": message_text},
                status=400,
            )
        return JsonResponse({"error": message_text}, status=400)

    if _is_htmx(request):
        messages = services.thread_messages(conversation)
        return render(
            request,
            "chat/fragments/message_list.html",
            {"conversation": conversation, "messages": messages},
        )
    response_payload = {
        "id": message.pk,
        "body": message.body,
        "sender_id": message.sender_id,
        "created_at": message.created_at.isoformat(),
        "attachments": [
            {"id": attachment.pk, "url": attachment.file.url}
            for attachment in message.attachments
        ],
    }
    return JsonResponse(response_payload, status=201)


@chat_login_required
@require_POST
def mark_read(request, pk):
    conversation, denied = _conversation_or_403(request, pk)
    if denied:
        return denied
    services.mark_read(conversation, request.user)
    if _is_htmx(request):
        response = HttpResponse(status=204)
        response["HX-Trigger"] = "chat:read"
        return response
    return JsonResponse({"unread": services.unread_count(request.user)})