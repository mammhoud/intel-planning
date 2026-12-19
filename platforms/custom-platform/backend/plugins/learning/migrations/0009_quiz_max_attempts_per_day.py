from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("learning", "0008_lesson_video_duration_seconds_lesson_video_provider_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="quiz",
            name="max_attempts_per_day",
            field=models.PositiveIntegerField(
                default=0,
                help_text="Attempts allowed per learner in a rolling 24h window; 0 means unlimited (see PL-136).",
                verbose_name="Max attempts per day",
            ),
        ),
    ]