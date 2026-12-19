"""Video-moment quiz submission API and lesson video helpers."""

from __future__ import annotations

import re

from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import (
    Http404,
    HttpResponse,
    HttpResponseBadRequest,
    HttpResponseForbidden,
    JsonResponse,
)
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from plugins.learning.management.services.enrollments import EnrollmentService
from plugins.learning.models import (
    Enrollment,
    Lesson,
    Quiz,
    QuizAnswer,
    QuizAttempt,
    QuizChoice,
    QuizQuestion,
)

from .common import _is_htmx, learning_login_required

YOUTUBE_RE = re.compile(
    r"(?:youtube\.com/(?:watch\?v=|embed/|shorts/)|youtu\.be/)([A-Za-z0-9_-]{6,})"
)
VIMEO_RE = re.compile(r"vimeo\.com/(?:video/)?(\d+)")

#: Attempts per quiz/user are throttled inside this rolling window when the
#: quiz declares a ``max_attempts_per_day`` limit (PL-136).
THROTTLE_WINDOW_HOURS = 24


def resolve_video(lesson: Lesson) -> dict | None:
    """Resolve the lesson's video into an embeddable player descriptor."""
    url = (lesson.video_url or "").strip()
    if not url:
        return None
    provider = lesson.video_provider or "auto"
    if provider == "auto":
        if "youtube" in url or "youtu.be" in url:
            provider = "youtube"
        elif "vimeo" in url:
            provider = "vimeo"
        else:
            provider = "html5"

    if provider in {"youtube", "vimeo"}:
        regex = YOUTUBE_RE if provider == "youtube" else VIMEO_RE
        match = regex.search(url)
        if provider == "youtube":
            # Privacy-enhanced host + ``dnt=1`` (PL-136): no tracking cookies
            # are set before the learner plays the video.
            embed_url = (
                f"https://www.youtube-nocookie.com/embed/{match.group(1)}?rel=0&dnt=1"
                if match
                else url
            )
        else:
            embed_url = (
                f"https://player.vimeo.com/video/{match.group(1)}?dnt=1"
                if match
                else url
            )
        return {
            "provider": provider,
            "url": url,
            "embed_url": embed_url,
            "is_iframe": True,
        }
    return {
        "provider": "html5",
        "url": url,
        "embed_url": url,
        "is_iframe": False,
    }


def _throttle_retry_after(quiz: Quiz, user) -> int:
    """Seconds until the oldest counted attempt leaves the throttle window."""
    since = timezone.now() - timezone.timedelta(hours=THROTTLE_WINDOW_HOURS)
    oldest = (
        QuizAttempt.objects.filter(quiz=quiz, user=user, started_at__gte=since)
        .order_by("started_at")
        .first()
    )
    if oldest is None or oldest.started_at is None:
        return THROTTLE_WINDOW_HOURS * 3600
    expires_at = oldest.started_at + timezone.timedelta(hours=THROTTLE_WINDOW_HOURS)
    seconds = (expires_at - timezone.now()).total_seconds()
    return max(1, int(seconds))


def throttle_allows(quiz: Quiz, user) -> int | None:
    """Return ``None`` when allowed, else seconds the caller must wait.

    ``max_attempts_per_day == 0`` means unlimited attempts (the default), so
    an unlimited quiz never throttles.
    """
    limit = quiz.max_attempts_per_day
    if not limit or limit <= 0:
        return None
    since = timezone.now() - timezone.timedelta(hours=THROTTLE_WINDOW_HOURS)
    recent = QuizAttempt.objects.filter(quiz=quiz, user=user, started_at__gte=since)
    if recent.count() < limit:
        return None
    return _throttle_retry_after(quiz, user)


def _throttled_response(request, quiz: Quiz, retry_after: int):
    message = (
        f"Daily attempt limit reached ({quiz.max_attempts_per_day} attempts per "
        f"{THROTTLE_WINDOW_HOURS}h). Try again in {retry_after} seconds."
    )
    if _is_htmx(request):
        response = HttpResponse(message, status=429)
    else:
        response = JsonResponse(
            {
                "error": message,
                "quiz": quiz.pk,
                "max_attempts_per_day": quiz.max_attempts_per_day,
            },
            status=429,
        )
    response["Retry-After"] = str(retry_after)
    return response


def quiz_payload(quiz: Quiz) -> dict:
    return {
        "id": quiz.pk,
        "title": quiz.title,
        "video_moment_seconds": quiz.video_moment_seconds,
        "video_trigger": quiz.video_trigger,
        "auto_pause": quiz.auto_pause,
        "allow_skip": quiz.allow_skip,
        "show_marker": quiz.show_marker,
        "require_correct_to_continue": quiz.require_correct_to_continue,
        "submit_url": f"/learning/lesson/{quiz.lesson_id}/quizzes/{quiz.pk}/submit/",
    }


def _selected_answer_for(question: QuizQuestion, request):
    key = f"question_{question.pk}"
    if question.question_type == QuizQuestion.QuestionType.MULTIPLE_SELECT:
        raw_ids = request.POST.getlist(key)
    elif question.question_type == QuizQuestion.QuestionType.SHORT_ANSWER:
        return [], (request.POST.get(key) or "").strip()
    else:
        raw_id = request.POST.get(key)
        raw_ids = [raw_id] if raw_id else []
    valid_ids = set(
        question.choices.filter(pk__in=[x for x in raw_ids if str(x).isdigit()]).values_list(
            "pk", flat=True
        )
    )
    return list(valid_ids), ""


@learning_login_required
@require_POST
def submit_quiz(request, lesson_id, quiz_id):
    lesson = get_object_or_404(
        Lesson.objects.select_related("module__course"), pk=lesson_id, is_active=True
    )
    course = lesson.module.course
    enrollment = EnrollmentService.verified_enrollment(request.user, course)
    if enrollment is None or not enrollment.has_verified_payment:
        return HttpResponseForbidden("Enrollment and payment verification required.")

    quiz = get_object_or_404(
        Quiz.objects.filter(lesson=lesson, is_active=True), pk=quiz_id
    )

    # PL-136 — a quiz with ``max_attempts_per_day`` set answers 429 +
    # ``Retry-After`` once the learner burned the rolling-window attempts.
    retry_after = throttle_allows(quiz, request.user)
    if retry_after is not None:
        return _throttled_response(request, quiz, retry_after)

    questions = list(
        quiz.questions.filter(is_active=True)
        .order_by("order")
        .prefetch_related("choices")
    )
    if not questions:
        message = "Quiz has no active questions."
        if _is_htmx(request):
            return HttpResponseBadRequest(message)
        return JsonResponse({"error": message}, status=400)

    with transaction.atomic():
        attempt = (
            QuizAttempt.objects.filter(
                user=request.user, quiz=quiz, status=QuizAttempt.Status.IN_PROGRESS
            )
            .order_by("-started_at")
            .first()
        )
        if attempt is None:
            attempt = QuizAttempt.objects.create(user=request.user, quiz=quiz)

        answers = []
        for question in questions:
            selected_ids, text_answer = _selected_answer_for(question, request)
            answer, _ = QuizAnswer.objects.get_or_create(
                attempt=attempt, question=question
            )
            answer.selected_choices.set(selected_ids)
            answer.text_answer = text_answer
            answer.save()
            try:
                answer.evaluate()
            except ValidationError:
                answer.is_correct = False
                answer.points_awarded = 0
                answer.save(update_fields=["is_correct", "points_awarded"])
            answers.append((question, answer))

        attempt.points_possible = sum(q.points for q in questions)
        attempt.points_earned = sum(a.points_awarded for _, a in answers)
        attempt.score = (
            (attempt.points_earned / attempt.points_possible) * 100
            if attempt.points_possible
            else 0
        )
        attempt.passed = attempt.score >= quiz.passing_score
        attempt.complete()

    if _is_htmx(request):
        result_rows = []
        for question, answer in answers:
            selected_texts = [
                choice.choice_text for choice in answer.selected_choices.all()
            ]
            correct_texts = (
                [
                    choice.choice_text
                    for choice in question.choices.filter(is_correct=True)
                ]
                if quiz.show_correct_answers
                else []
            )
            result_rows.append(
                {
                    "question": question,
                    "answer": answer,
                    "is_correct": answer.is_correct,
                    "selected_texts": selected_texts,
                    "correct_texts": correct_texts,
                    "explanation": question.explanation if quiz.show_explanation else "",
                }
            )
        return render(
            request,
            "learning/fragments/quiz_result.html",
            {
                "quiz": quiz,
                "attempt": attempt,
                "results": result_rows,
                "show_explanation": quiz.show_explanation,
                "show_correct_answers": quiz.show_correct_answers,
            },
        )

    return JsonResponse(
        {
            "quiz": quiz.pk,
            "attempt_id": attempt.attempt_id,
            "score": float(attempt.score or 0),
            "passed": bool(attempt.passed),
            "points_earned": attempt.points_earned,
            "points_possible": attempt.points_possible,
            "questions": [
                {
                    "id": question.pk,
                    "is_correct": answer.is_correct,
                    "points_awarded": answer.points_awarded,
                    "explanation": (
                        question.explanation if quiz.show_explanation else ""
                    ),
                }
                for question, answer in answers
            ],
        }
    )