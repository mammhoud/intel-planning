import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("chat", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="chatmessage",
            name="notified",
            field=models.BooleanField(
                default=False,
                help_text="Set once the unread fallback notification was sent.",
                verbose_name="Participants notified",
            ),
        ),
        migrations.CreateModel(
            name="ChatAttachment",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("original_name", models.CharField(
                    blank=True,
                    help_text="Name of the file as the participant uploaded it.",
                    max_length=255,
                    verbose_name="Original name",
                )),
                (
                    "file",
                    models.FileField(upload_to="chat/attachments/%Y/%m/%d/", verbose_name="File"),
                ),
                ("content_type", models.CharField(blank=True, max_length=120, verbose_name="Type")),
                ("size", models.PositiveIntegerField(default=0, verbose_name="Size (bytes)")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Sent at")),
                (
                    "conversation",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="attachments",
                        to="chat.conversation",
                        verbose_name="Conversation",
                    ),
                ),
                (
                    "message",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="attachment_files",
                        to="chat.chatmessage",
                        verbose_name="Message",
                    ),
                ),
                (
                    "uploaded_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="chat_attachments",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="Uploaded by",
                    ),
                ),
            ],
            options={
                "verbose_name": "Chat attachment",
                "verbose_name_plural": "Chat attachments",
                "ordering": ["created_at"],
            },
        ),
        migrations.AddIndex(
            model_name="chatattachment",
            index=models.Index(fields=["conversation", "created_at"], name="chat_chatat_convers_fe0059_idx"),
        ),
    ]