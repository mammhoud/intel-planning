from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("learning", "0007_quiz_quizattempt_quizquestion_quizchoice_quizanswer_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="lesson",
            name="video_url",
            field=models.URLField(blank=True, verbose_name="Video URL"),
        ),
        migrations.AddField(
            model_name="lesson",
            name="video_provider",
            field=models.CharField(
                choices=[
                    ("auto", "Auto-detect"),
                    ("youtube", "YouTube"),
                    ("vimeo", "Vimeo"),
                    ("html5", "HTML5 media URL"),
                ],
                default="auto",
                help_text="Auto-detect picks YouTube/Vimeo or falls back to HTML5 <video>.",
                max_length=20,
                verbose_name="Video provider",
            ),
        ),
        migrations.AddField(
            model_name="lesson",
            name="video_duration_seconds",
            field=models.PositiveIntegerField(
                default=0,
                help_text="0 when unknown; used to clamp video-moment quizzes.",
                verbose_name="Video duration (seconds)",
            ),
        ),
        migrations.AddField(
            model_name="lesson",
            name="video_transcript",
            field=models.TextField(blank=True, verbose_name="Video transcript"),
        ),
        migrations.AddField(
            model_name="quiz",
            name="video_moment_seconds",
            field=models.PositiveIntegerField(
                default=0,
                help_text="Moment in the lesson video when this quiz is offered.",
                verbose_name="Video moment (seconds)",
            ),
        ),
        migrations.AddField(
            model_name="quiz",
            name="video_trigger",
            field=models.CharField(
                choices=[("pause", "Pause at moment"), ("badge", "Show inline marker only"), ("end", "At video end")],
                default="pause",
                max_length=20,
                verbose_name="Video trigger",
            ),
        ),
        migrations.AddField(
            model_name="quiz",
            name="auto_pause",
            field=models.BooleanField(
                default=True,
                help_text="Pause playback when the quiz panel opens.",
                verbose_name="Pause video",
            ),
        ),
        migrations.AddField(
            model_name="quiz",
            name="allow_skip",
            field=models.BooleanField(
                default=True,
                help_text="Learner may dismiss the quiz and continue watching.",
                verbose_name="Allow skipping",
            ),
        ),
        migrations.AddField(
            model_name="quiz",
            name="show_marker",
            field=models.BooleanField(
                default=True,
                help_text="Show a marker on the lesson video timeline.",
                verbose_name="Show video marker",
            ),
        ),
        migrations.AddField(
            model_name="quiz",
            name="require_correct_to_continue",
            field=models.BooleanField(
                default=False,
                help_text="Learner must answer correctly before continuing the video.",
                verbose_name="Require correct answer",
            ),
        ),
        migrations.AddField(
            model_name="quiz",
            name="show_explanation",
            field=models.BooleanField(
                default=True,
                help_text="Return question explanations after submission.",
                verbose_name="Show explanation",
            ),
        ),
        migrations.AddField(
            model_name="quizquestion",
            name="hint",
            field=models.CharField(
                blank=True,
                help_text="Optional hint shown before the learner answers.",
                max_length=300,
                verbose_name="Hint",
            ),
        ),
        migrations.AddField(
            model_name="quizquestion",
            name="case_sensitive",
            field=models.BooleanField(
                default=False,
                help_text="For short-answer questions, compare the answer case-sensitively.",
                verbose_name="Case-sensitive answer",
            ),
        ),
        migrations.AddField(
            model_name="quizquestion",
            name="expected_answer",
            field=models.CharField(
                blank=True,
                help_text="Accepted answer for auto-graded short-answer questions.",
                max_length=500,
                verbose_name="Expected short answer",
            ),
        ),
    ]