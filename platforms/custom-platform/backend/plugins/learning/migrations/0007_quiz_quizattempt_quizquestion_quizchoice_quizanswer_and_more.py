import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("learning", "0006_coursetranslation"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Quiz",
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
                ("title", models.CharField(max_length=255, verbose_name="Title")),
                ("description", models.TextField(blank=True, verbose_name="Description")),
                (
                    "passing_score",
                    models.PositiveIntegerField(
                        default=70,
                        help_text="Minimum percentage to pass",
                        verbose_name="Passing Score (%)",
                    ),
                ),
                (
                    "time_limit",
                    models.PositiveIntegerField(
                        default=0,
                        help_text="0 for no time limit",
                        verbose_name="Time Limit (minutes)",
                    ),
                ),
                (
                    "max_attempts",
                    models.PositiveIntegerField(
                        default=0,
                        help_text="0 for unlimited attempts",
                        verbose_name="Max Attempts",
                    ),
                ),
                (
                    "video_moment_seconds",
                    models.PositiveIntegerField(
                        default=0,
                        help_text="Moment in the lesson video when this quiz is offered.",
                        verbose_name="Video moment (seconds)",
                    ),
                ),
                (
                    "video_trigger",
                    models.CharField(
                        choices=[
                            ("pause", "Pause at moment"),
                            ("badge", "Show inline marker only"),
                            ("end", "At video end"),
                        ],
                        default="pause",
                        max_length=20,
                        verbose_name="Video trigger",
                    ),
                ),
                (
                    "auto_pause",
                    models.BooleanField(
                        default=True,
                        help_text="Pause playback when the quiz panel opens.",
                        verbose_name="Pause video",
                    ),
                ),
                (
                    "allow_skip",
                    models.BooleanField(
                        default=True,
                        help_text="Learner may dismiss the quiz and continue watching.",
                        verbose_name="Allow skipping",
                    ),
                ),
                (
                    "show_marker",
                    models.BooleanField(
                        default=True,
                        help_text="Show a marker on the lesson video timeline.",
                        verbose_name="Show video marker",
                    ),
                ),
                (
                    "require_correct_to_continue",
                    models.BooleanField(
                        default=False,
                        help_text="Learner must answer correctly before continuing the video.",
                        verbose_name="Require correct answer",
                    ),
                ),
                (
                    "show_explanation",
                    models.BooleanField(
                        default=True,
                        help_text="Return question explanations after submission.",
                        verbose_name="Show explanation",
                    ),
                ),
                (
                    "shuffle_questions",
                    models.BooleanField(default=False, verbose_name="Shuffle Questions"),
                ),
                (
                    "show_correct_answers",
                    models.BooleanField(
                        default=True,
                        help_text="Show correct answers after quiz completion",
                        verbose_name="Show Correct Answers",
                    ),
                ),
                ("is_active", models.BooleanField(default=True, verbose_name="Is Active")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "lesson",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="quizzes",
                        to="learning.lesson",
                        verbose_name="Lesson",
                    ),
                ),
            ],
            options={
                "verbose_name": "Quiz",
                "verbose_name_plural": "Quizzes",
                "ordering": ["title"],
            },
        ),
        migrations.CreateModel(
            name="QuizAttempt",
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
                (
                    "attempt_id",
                    models.CharField(editable=False, max_length=50, unique=True),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("in_progress", "In Progress"),
                            ("completed", "Completed"),
                            ("timed_out", "Timed Out"),
                        ],
                        default="in_progress",
                        max_length=20,
                        verbose_name="Status",
                    ),
                ),
                (
                    "score",
                    models.DecimalField(
                        blank=True, decimal_places=2, max_digits=5, null=True, verbose_name="Score (%)"
                    ),
                ),
                (
                    "points_earned",
                    models.PositiveIntegerField(default=0, verbose_name="Points Earned"),
                ),
                (
                    "points_possible",
                    models.PositiveIntegerField(default=0, verbose_name="Points Possible"),
                ),
                (
                    "passed",
                    models.BooleanField(blank=True, null=True, verbose_name="Passed"),
                ),
                ("started_at", models.DateTimeField(auto_now_add=True, verbose_name="Started At")),
                (
                    "completed_at",
                    models.DateTimeField(blank=True, null=True, verbose_name="Completed At"),
                ),
                (
                    "time_spent",
                    models.PositiveIntegerField(default=0, verbose_name="Time Spent (seconds)"),
                ),
                (
                    "quiz",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="attempts",
                        to="learning.quiz",
                        verbose_name="Quiz",
                    ),
                ),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="quiz_attempts",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="User",
                    ),
                ),
            ],
            options={
                "verbose_name": "Quiz Attempt",
                "verbose_name_plural": "Quiz Attempts",
                "ordering": ["-started_at"],
            },
        ),
        migrations.CreateModel(
            name="QuizQuestion",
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
                (
                    "question_type",
                    models.CharField(
                        choices=[
                            ("multiple_choice", "Multiple Choice"),
                            ("true_false", "True/False"),
                            ("short_answer", "Short Answer"),
                            ("multiple_select", "Multiple Select"),
                        ],
                        default="multiple_choice",
                        max_length=20,
                        verbose_name="Question Type",
                    ),
                ),
                ("question_text", models.TextField(verbose_name="Question")),
                (
                    "explanation",
                    models.TextField(
                        blank=True,
                        help_text="Explanation shown after answering",
                        verbose_name="Explanation",
                    ),
                ),
                ("points", models.PositiveIntegerField(default=1, verbose_name="Points")),
                ("order", models.PositiveIntegerField(default=0, verbose_name="Order")),
                (
                    "hint",
                    models.CharField(
                        blank=True,
                        help_text="Optional hint shown before the learner answers.",
                        max_length=300,
                        verbose_name="Hint",
                    ),
                ),
                (
                    "case_sensitive",
                    models.BooleanField(
                        default=False,
                        help_text="For short-answer questions, compare the answer case-sensitively.",
                        verbose_name="Case-sensitive answer",
                    ),
                ),
                (
                    "expected_answer",
                    models.CharField(
                        blank=True,
                        help_text="Accepted answer for auto-graded short-answer questions.",
                        max_length=500,
                        verbose_name="Expected short answer",
                    ),
                ),
                ("is_active", models.BooleanField(default=True, verbose_name="Is Active")),
                (
                    "quiz",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="questions",
                        to="learning.quiz",
                        verbose_name="Quiz",
                    ),
                ),
            ],
            options={
                "verbose_name": "Quiz Question",
                "verbose_name_plural": "Quiz Questions",
                "ordering": ["order"],
            },
        ),
        migrations.CreateModel(
            name="QuizChoice",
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
                ("choice_text", models.CharField(max_length=500, verbose_name="Choice Text")),
                ("is_correct", models.BooleanField(default=False, verbose_name="Is Correct")),
                ("order", models.PositiveIntegerField(default=0, verbose_name="Order")),
                (
                    "question",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="choices",
                        to="learning.quizquestion",
                        verbose_name="Question",
                    ),
                ),
            ],
            options={
                "verbose_name": "Quiz Choice",
                "verbose_name_plural": "Quiz Choices",
                "ordering": ["order"],
            },
        ),
        migrations.CreateModel(
            name="QuizAnswer",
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
                ("text_answer", models.TextField(blank=True, help_text="For short answer questions", verbose_name="Text Answer")),
                (
                    "is_correct",
                    models.BooleanField(blank=True, null=True, verbose_name="Is Correct"),
                ),
                (
                    "points_awarded",
                    models.PositiveIntegerField(default=0, verbose_name="Points Awarded"),
                ),
                ("answered_at", models.DateTimeField(auto_now_add=True, verbose_name="Answered At")),
                (
                    "attempt",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="answers",
                        to="learning.quizattempt",
                        verbose_name="Attempt",
                    ),
                ),
                (
                    "question",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="user_answers",
                        to="learning.quizquestion",
                        verbose_name="Question",
                    ),
                ),
                (
                    "selected_choices",
                    models.ManyToManyField(
                        blank=True,
                        related_name="selected_in_answers",
                        to="learning.quizchoice",
                        verbose_name="Selected Choices",
                    ),
                ),
            ],
            options={
                "verbose_name": "Quiz Answer",
                "verbose_name_plural": "Quiz Answers",
            },
        ),
        migrations.AddIndex(
            model_name="quizattempt",
            index=models.Index(fields=["user", "quiz"], name="learning_qu_user_id_4f9911_idx"),
        ),
        migrations.AddIndex(
            model_name="quizattempt",
            index=models.Index(fields=["attempt_id"], name="learning_qu_attempt_17c0af_idx"),
        ),
        migrations.AlterUniqueTogether(
            name="quizanswer",
            unique_together={("attempt", "question")},
        ),
    ]