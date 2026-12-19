"""Tests for the chat app: conversations, access control, HTMX and inbox."""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from apps.chat import notifications, services
from apps.chat.models import (
    ChatAttachment,
    ChatMessage,
    Conversation,
    ConversationParticipant,
)
from apps.domain.models import Workspace
from plugins.learning.models import Course, Enrollment


class ChatTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.instructor = User.objects.create_user(
            "teacher@example.com", "teacher@example.com", "pass-1234"
        )
        cls.student = User.objects.create_user(
            "student@example.com", "student@example.com", "pass-1234"
        )
        cls.outsider = User.objects.create_user(
            "outsider@example.com", "outsider@example.com", "pass-1234"
        )
        cls.course = Course.objects.create(
            title="Chat Course",
            short_description="A course for messaging.",
            instructor=cls.instructor,
            is_published=True,
        )
        cls.workspace = Workspace.objects.create(
            name="Chat Workspace", creator=cls.instructor, is_active=True
        )

    def test_course_conversation_adds_student_and_teacher_participants(self):
        Enrollment.objects.create(user=self.student, course=self.course)
        conversation = services.course_conversation(self.course, self.student)
        roles = dict(
            ConversationParticipant.objects.filter(
                conversation=conversation
            ).values_list("user_id", "role")
        )
        self.assertEqual(roles[self.student.pk], ConversationParticipant.Role.STUDENT)
        self.assertEqual(roles[self.instructor.pk], ConversationParticipant.Role.TEACHER)
        self.assertTrue(services.can_access(self.student, conversation))
        self.assertTrue(services.can_access(self.instructor, conversation))
        self.assertFalse(services.can_access(self.outsider, conversation))

    def test_workspace_conversation_marks_requester_and_creator(self):
        conversation = services.workspace_conversation(self.workspace, self.student)
        self.assertEqual(conversation.workspace, self.workspace)
        self.assertEqual(conversation.created_by, self.student)
        participant_roles = dict(
            ConversationParticipant.objects.filter(
                conversation=conversation
            ).values_list("user_id", "role")
        )
        self.assertEqual(
            participant_roles[self.instructor.pk],
            ConversationParticipant.Role.WORKSPACE_OWNER,
        )
        self.assertEqual(
            participant_roles[self.student.pk],
            ConversationParticipant.Role.WORKSPACE_OWNER,
        )

    def test_post_message_rejects_blank_and_outsider(self):
        conversation = services.course_conversation(self.course, self.student)
        with self.assertRaises(Exception):
            services.post_message(conversation, self.student, "   ")
        with self.assertRaises(PermissionError):
            services.post_message(conversation, self.outsider, "hello")
        message = services.post_message(conversation, self.student, "Hello teacher")
        self.assertEqual(message.body, "Hello teacher")
        conversation.refresh_from_db()
        self.assertIsNotNone(conversation.last_message_at)

    def test_mark_read_updates_participant_and_read_by(self):
        conversation = services.course_conversation(self.course, self.student)
        message = services.post_message(conversation, self.student, "Version one")
        # Instructor has not read the student's message yet.
        self.assertFalse(message.read_by.filter(pk=self.instructor.pk).exists())
        services.mark_read(conversation, self.instructor)
        self.assertTrue(message.read_by.filter(pk=self.instructor.pk).exists())
        participant = ConversationParticipant.objects.get(
            conversation=conversation, user=self.instructor
        )
        self.assertIsNotNone(participant.last_read_at)

    def test_unauthenticated_inbox_redirects_to_login(self):
        response = self.client.get(reverse("chat:inbox"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_inbox_lists_user_conversations_and_workspaces(self):
        conversation = services.course_conversation(self.course, self.student)
        self.client.force_login(self.student)
        response = self.client.get(reverse("chat:inbox"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.course.title)
        self.assertContains(response, self.workspace.name)
        self.assertContains(
            response, reverse("chat:conversation", kwargs={"pk": conversation.pk})
        )

    def test_conversation_detail_403_for_non_participant(self):
        conversation = services.course_conversation(self.course, self.student)
        self.client.force_login(self.outsider)
        response = self.client.get(
            reverse("chat:conversation", kwargs={"pk": conversation.pk})
        )
        self.assertEqual(response.status_code, 403)
        self.client.force_login(self.student)
        response = self.client.get(
            reverse("chat:conversation", kwargs={"pk": conversation.pk})
        )
        self.assertEqual(response.status_code, 200)

    def test_send_message_htmx_returns_fragment_and_persists(self):
        conversation = services.course_conversation(self.course, self.student)
        self.client.force_login(self.student)
        url = reverse("chat:send_message", kwargs={"pk": conversation.pk})
        response = self.client.post(
            url, {"body": "Question about lesson one"}, HTTP_HX_REQUEST="true"
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Question about lesson one")
        self.assertEqual(conversation.messages.count(), 1)

        json_response = self.client.post(url, {"body": "Second message"})
        self.assertEqual(json_response.status_code, 201)
        self.assertEqual(json_response.json()["body"], "Second message")

    def test_start_course_conversation_requires_enrollment(self):
        self.client.force_login(self.student)
        url = reverse("chat:start_course", kwargs={"slug": self.course.slug})
        response = self.client.post(url)
        self.assertEqual(response.status_code, 403)

        Enrollment.objects.create(user=self.student, course=self.course)
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        conversation = Conversation.objects.get(course=self.course)
        self.assertEqual(
            response["Location"],
            reverse("chat:conversation", kwargs={"pk": conversation.pk}),
        )

    def test_start_workspace_conversation_redirects_to_thread(self):
        self.client.force_login(self.student)
        url = reverse("chat:start_workspace", kwargs={"workspace_id": self.workspace.pk})
        response = self.client.post(url, HTTP_HX_REQUEST="true")
        self.assertEqual(response.status_code, 204)
        conversation = Conversation.objects.get(workspace=self.workspace)
        self.assertEqual(
            response["HX-Redirect"],
            reverse("chat:conversation", kwargs={"pk": conversation.pk}),
        )
        self.assertTrue(ChatMessage.objects.filter(conversation=conversation).count() == 0)

    # ── PL-135: attachments, notifications and live polling ──────────────

    def _conversation(self):
        return services.course_conversation(self.course, self.student)

    def test_attachment_upload_stores_file_for_participants_only(self):
        conversation = self._conversation()

        def handout():
            return SimpleUploadedFile(
                "handout.txt", b"lesson notes", content_type="text/plain"
            )

        self.client.force_login(self.outsider)
        response = self.client.post(
            reverse("chat:upload_attachment", kwargs={"pk": conversation.pk}),
            {"attachment": handout()},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 403)

        self.client.force_login(self.student)
        response = self.client.post(
            reverse("chat:upload_attachment", kwargs={"pk": conversation.pk}),
            {"attachment": handout()},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "handout.txt")
        attachment = ChatAttachment.objects.get(conversation=conversation)
        self.assertEqual(attachment.size, len(b"lesson notes"))
        self.assertFalse(attachment.is_image)
        self.assertEqual(attachment.original_name, "handout.txt")

    def test_oversized_attachment_is_rejected(self):
        conversation = self._conversation()
        big = SimpleUploadedFile(
            "big.pdf", b"x" * 100, content_type="application/pdf"
        )
        with self.settings():
            services.MAX_ATTACHMENT_BYTES = 1
            with self.assertRaises(Exception):
                services.add_attachment(conversation, self.student, big)

    def test_message_carries_attachments_posted_with_id_list(self):
        conversation = self._conversation()
        self.client.force_login(self.student)
        upload = SimpleUploadedFile(
            "notes.txt", b"first", content_type="text/plain"
        )
        response = self.client.post(
            reverse("chat:upload_attachment", kwargs={"pk": conversation.pk}),
            {"attachment": upload},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        attachment = ChatAttachment.objects.get(conversation=conversation)

        response = self.client.post(
            reverse("chat:send_message", kwargs={"pk": conversation.pk}),
            {"body": "See attached", "attachments": str(attachment.pk)},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "notes.txt")
        attachment.refresh_from_db()
        self.assertIsNotNone(attachment.message)

    def test_post_message_emails_the_other_participant(self):
        conversation = self._conversation()
        mail.outbox = []
        message = services.post_message(conversation, self.student, "Any update?")
        self.assertIn(self.instructor.email, mail.outbox[0].to)
        self.assertIn(message.body, mail.outbox[0].body)
        self.assertIn(str(conversation.pk), mail.outbox[0].body)
        message.refresh_from_db()
        self.assertTrue(message.notified)

    def test_notify_unread_messages_only_mails_once(self):
        conversation = self._conversation()
        mail.outbox = []
        notifications.notify_unread_messages(older_than_minutes=0)
        self.assertEqual(len(mail.outbox), 0)  # no message exists yet

        # A message created outside the service path (no immediate mail) is
        # swept by the bulk notifier exactly once.
        message = ChatMessage.objects.create(
            conversation=conversation, sender=self.student, body="Ping"
        )
        mail.outbox = []
        notifications.notify_unread_messages(older_than_minutes=0)
        self.assertEqual(len(mail.outbox), 1)
        message.refresh_from_db()
        self.assertTrue(message.notified)

        notifications.notify_unread_messages(older_than_minutes=0)
        self.assertEqual(len(mail.outbox), 1)  # already mailed once

    def test_conversation_messages_fragment_supports_polling(self):
        conversation = self._conversation()
        services.post_message(conversation, self.student, "Polled message")
        self.client.force_login(self.student)
        response = self.client.get(
            reverse("chat:conversation_messages", kwargs={"pk": conversation.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Polled message")
        self.assertNotContains(response, "chat-composer")

    def test_inbox_unread_badge_fragment_reflects_unread_count(self):
        conversation = self._conversation()
        services.post_message(conversation, self.student, "Unread check")
        self.client.force_login(self.instructor)
        response = self.client.get(reverse("chat:inbox_unread"))
        self.assertContains(response, "1 UNREAD")
        services.mark_read(conversation, self.instructor)
        response = self.client.get(reverse("chat:inbox_unread"))
        self.assertContains(response, "ALL READ")