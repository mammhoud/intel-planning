"""Tests for video-moment quizzes, teacher editing and role summaries."""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from plugins.learning.models import (
    Course,
    Enrollment,
    Lesson,
    Module,
    Quiz,
    QuizAttempt,
    QuizChoice,
    QuizQuestion,
)
from plugins.learning.views.quizzes import quiz_payload, resolve_video


class LearningControlsTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.instructor = User.objects.create_user(
            "instructor@example.com", "instructor@example.com", "pass-1234"
        )
        cls.learner = User.objects.create_user(
            "student@example.com", "student@example.com", "pass-1234"
        )
        cls.outsider = User.objects.create_user(
            "other@example.com", "other@example.com", "pass-1234"
        )
        cls.editor = User.objects.create_user(
            "editor@example.com", "editor@example.com", "pass-1234"
        )
        editor_group = Group.objects.create(name="Editor Group")
        cls.editor.groups.add(editor_group)

        cls.course = Course.objects.create(
            title="Video Controls Course",
            short_description="Original short description.",
            description="<p>Original full description.</p>",
            instructor=cls.instructor,
            is_published=True,
        )
        cls.module = Module.objects.create(course=cls.course, title="Module One", order=1)
        cls.lesson = Lesson.objects.create(
            module=cls.module,
            title="Lesson With Video",
            order=1,
            is_active=True,
            video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            video_provider="auto",
            video_duration_seconds=120,
            video_transcript="A transcript of the lesson.",
        )
        cls.quiz = Quiz.objects.create(
            lesson=cls.lesson,
            title="Video moment check",
            description="Check understanding at 45 seconds.",
            video_moment_seconds=45,
            video_trigger=Quiz.VideoTrigger.PAUSE,
            auto_pause=True,
            allow_skip=True,
            show_marker=True,
            show_explanation=True,
        )
        cls.question = QuizQuestion.objects.create(
            quiz=cls.quiz,
            question_type=QuizQuestion.QuestionType.MULTIPLE_CHOICE,
            question_text="What happens at 45 seconds?",
            explanation="The check appears at 45 seconds.",
            points=2,
            order=1,
            hint="Think about the timeline.",
        )
        cls.correct_choice = QuizChoice.objects.create(
            question=cls.question, choice_text="A quiz opens", is_correct=True, order=1
        )
        cls.wrong_choice = QuizChoice.objects.create(
            question=cls.question, choice_text="The lesson ends", is_correct=False, order=2
        )
        cls.enrollment = Enrollment.objects.create(
            user=cls.learner, course=cls.course, status=Enrollment.Status.ACTIVE
        )

    def test_video_fields_and_quiz_moment_options_persist(self):
        self.lesson.refresh_from_db()
        quiz = Quiz.objects.get(pk=self.quiz.pk)
        self.assertEqual(self.lesson.video_provider, "auto")
        self.assertEqual(self.lesson.video_duration_seconds, 120)
        self.assertEqual(quiz.video_moment_seconds, 45)
        self.assertTrue(quiz.auto_pause)
        self.assertTrue(quiz.show_marker)
        payload = quiz_payload(quiz)
        self.assertEqual(payload["video_trigger"], "pause")
        self.assertEqual(payload["video_moment_seconds"], 45)
        self.assertIn("submit_url", payload)

    def test_resolve_video_supports_youtube_vimeo_and_html5(self):
        youtube = resolve_video(self.lesson)
        self.assertEqual(youtube["provider"], "youtube")
        # PL-136 — privacy-enhanced host, no tracking cookies before play.
        self.assertIn("youtube-nocookie.com/embed/dQw4w9WgXcQ", youtube["embed_url"])
        self.assertIn("dnt=1", youtube["embed_url"])

        self.lesson.video_url = "https://vimeo.com/123456789"
        vimeo = resolve_video(self.lesson)
        self.assertEqual(vimeo["provider"], "vimeo")
        self.assertIn("player.vimeo.com/video/123456789", vimeo["embed_url"])
        self.assertIn("dnt=1", vimeo["embed_url"])

        self.lesson.video_url = "https://cdn.example.com/lesson.mp4"
        self.lesson.video_provider = "auto"
        html5 = resolve_video(self.lesson)
        self.assertEqual(html5["provider"], "html5")
        self.assertFalse(html5["is_iframe"])

    def test_quiz_submit_grades_and_returns_explanation(self):
        self.client.force_login(self.learner)
        url = reverse(
            "learning:quiz_submit",
            kwargs={"lesson_id": self.lesson.pk, "quiz_id": self.quiz.pk},
        )
        response = self.client.post(
            url, {f"question_{self.question.pk}": self.correct_choice.pk}
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["score"], 100.0)
        self.assertTrue(data["passed"])
        self.assertEqual(data["points_earned"], 2)
        self.assertEqual(data["questions"][0]["explanation"], self.question.explanation)
        attempt = QuizAttempt.objects.get(attempt_id=data["attempt_id"])
        self.assertEqual(attempt.status, QuizAttempt.Status.COMPLETED)

    def test_quiz_submit_wrong_answer_scores_zero(self):
        self.client.force_login(self.learner)
        url = reverse(
            "learning:quiz_submit",
            kwargs={"lesson_id": self.lesson.pk, "quiz_id": self.quiz.pk},
        )
        response = self.client.post(
            url, {f"question_{self.question.pk}": self.wrong_choice.pk}
        )
        data = response.json()
        self.assertEqual(data["score"], 0.0)
        self.assertFalse(data["passed"])
        self.assertFalse(data["questions"][0]["is_correct"])

    def test_quiz_submit_requires_verified_enrollment(self):
        url = reverse(
            "learning:quiz_submit",
            kwargs={"lesson_id": self.lesson.pk, "quiz_id": self.quiz.pk},
        )
        self.client.force_login(self.outsider)
        response = self.client.post(
            url, {f"question_{self.question.pk}": self.correct_choice.pk}
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(QuizAttempt.objects.filter(user=self.outsider).exists())

    def test_short_answer_respects_case_sensitivity_and_explanation_toggle(self):
        quiz = Quiz.objects.create(
            lesson=self.lesson,
            title="Short answer check",
            show_explanation=False,
            passing_score=50,
        )
        question = QuizQuestion.objects.create(
            quiz=quiz,
            question_type=QuizQuestion.QuestionType.SHORT_ANSWER,
            question_text="Name the framework.",
            expected_answer="Django",
            case_sensitive=True,
            explanation="It is Django.",
            points=1,
        )
        Enrollment.objects.get(user=self.learner, course=self.course)
        self.client.force_login(self.learner)
        url = reverse(
            "learning:quiz_submit",
            kwargs={"lesson_id": self.lesson.pk, "quiz_id": quiz.pk},
        )
        wrong = self.client.post(url, {f"question_{question.pk}": "django"}).json()
        self.assertFalse(wrong["questions"][0]["is_correct"])
        self.assertEqual(wrong["questions"][0]["explanation"], "")

        right = self.client.post(url, {f"question_{question.pk}": "Django"}).json()
        self.assertTrue(right["questions"][0]["is_correct"])
        self.assertTrue(right["passed"])

    def test_quiz_submit_htmx_returns_result_fragment(self):
        self.client.force_login(self.learner)
        url = reverse(
            "learning:quiz_submit",
            kwargs={"lesson_id": self.lesson.pk, "quiz_id": self.quiz.pk},
        )
        response = self.client.post(
            url,
            {f"question_{self.question.pk}": self.correct_choice.pk},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "PASSED")
        self.assertContains(response, "The check appears at 45 seconds.")

    def test_lesson_reader_renders_video_marker_and_quiz_panel(self):
        self.client.force_login(self.learner)
        response = self.client.get(
            reverse(
                "learning:course_watch_lesson",
                kwargs={"slug": self.course.slug, "lesson_id": self.lesson.pk},
            )
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "youtube-nocookie.com/embed/dQw4w9WgXcQ")
        self.assertContains(response, 'data-provider="youtube"')
        self.assertContains(response, "data-quiz-marker")
        self.assertContains(response, "quiz-panel-")
        self.assertContains(response, "What happens at 45 seconds?")
        self.assertContains(response, "MESSAGE INSTRUCTOR")
        self.assertContains(response, "learning-video.js")

    def test_quiz_throttle_limits_attempts_with_retry_after(self):
        """PL-136 — a quiz with a per-day cap answers 429 + Retry-After."""
        quiz = self.quiz
        quiz.max_attempts_per_day = 1
        quiz.save(update_fields=["max_attempts_per_day"])

        url = reverse(
            "learning:quiz_submit",
            kwargs={"lesson_id": self.lesson.pk, "quiz_id": quiz.pk},
        )
        self.client.force_login(self.learner)
        first = self.client.post(
            url, {f"question_{self.question.pk}": self.correct_choice.pk}
        )
        self.assertEqual(first.status_code, 200)

        throttled = self.client.post(
            url, {f"question_{self.question.pk}": self.correct_choice.pk}
        )
        self.assertEqual(throttled.status_code, 429)
        self.assertIn("Retry-After", throttled)
        self.assertEqual(
            int(throttled["Retry-After"]),
            max(1, int(throttled["Retry-After"])),
        )
        self.assertGreaterEqual(
            QuizAttempt.objects.filter(quiz=quiz, user=self.learner).count(), 1
        )

        # A second learner keeps their own attempt budget.
        Enrollment.objects.create(user=self.outsider, course=self.course)
        self.client.force_login(self.outsider)
        other = self.client.post(
            url, {f"question_{self.question.pk}": self.correct_choice.pk}
        )
        self.assertEqual(other.status_code, 200)

    def test_unlimited_quiz_never_throttles(self):
        url = reverse(
            "learning:quiz_submit",
            kwargs={"lesson_id": self.lesson.pk, "quiz_id": self.quiz.pk},
        )
        self.assertEqual(self.quiz.max_attempts_per_day, 0)
        self.client.force_login(self.learner)
        for _ in range(3):
            response = self.client.post(
                url, {f"question_{self.question.pk}": self.correct_choice.pk}
            )
            self.assertEqual(response.status_code, 200)

    def test_teaching_dashboard_lists_instructor_courses(self):
        self.client.force_login(self.instructor)
        response = self.client.get(reverse("learning:teaching"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Video Controls Course")
        self.assertContains(response, "EDIT DESCRIPTION")

    def test_course_description_edit_allows_instructor_and_manager_only(self):
        url = reverse(
            "learning:course_description_edit",
            kwargs={"slug": self.course.slug},
        )

        self.client.force_login(self.learner)
        self.assertEqual(
            self.client.post(url, {"short_description": "hacked"}).status_code, 403
        )
        self.assertEqual(self.client.get(url).status_code, 403)

        self.client.force_login(self.outsider)
        self.assertEqual(self.client.get(url).status_code, 403)

        self.client.force_login(self.instructor)
        response = self.client.post(
            url,
            {
                "short_description": "Instructor updated short.",
                "description": "<p>Instructor updated full.</p>",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.course.refresh_from_db()
        self.assertEqual(self.course.short_description, "Instructor updated short.")
        self.assertIn("Instructor updated full.", self.course.description)

        self.client.force_login(self.editor)
        response = self.client.post(
            url,
            {
                "short_description": "Editor updated short.",
                "description": "<p>Editor updated full.</p>",
            },
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 204)
        self.course.refresh_from_db()
        self.assertEqual(self.course.short_description, "Editor updated short.")

    def test_auth_status_reports_roles_and_management_flag(self):
        response = self.client.get(reverse("auth_status_api"))
        self.assertEqual(response.json()["roles"], [])
        self.assertFalse(response.json()["can_manage_courses"])

        self.client.force_login(self.learner)
        data = self.client.get(reverse("auth_status_api")).json()
        self.assertIn("student", data["roles"])
        self.assertFalse(data["can_manage_courses"])

        self.client.force_login(self.instructor)
        data = self.client.get(reverse("auth_status_api")).json()
        self.assertIn("teacher", data["roles"])

        self.client.force_login(self.editor)
        data = self.client.get(reverse("auth_status_api")).json()
        self.assertIn("editor", data["roles"])
        self.assertTrue(data["can_manage_courses"])

    def test_seed_learning_creates_idempotent_video_moment_demo_quiz(self):
        from plugins.learning.management.commands.seed_learning import Command

        Command().handle()
        first_lesson = Lesson.objects.filter(
            module__course__slug="ship-django-products"
        ).order_by("module__order", "order").first()
        self.assertIsNotNone(first_lesson)
        quiz = Quiz.objects.get(lesson=first_lesson, title="Video moment check")
        self.assertGreater(quiz.video_moment_seconds, 0)
        self.assertEqual(quiz.questions.filter(is_active=True).count(), 1)

        Command().handle()
        self.assertEqual(
            Quiz.objects.filter(lesson=first_lesson, title="Video moment check").count(),
            1,
        )