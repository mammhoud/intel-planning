import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="PluginState",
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
                    "plugin_name",
                    models.CharField(max_length=64, unique=True, verbose_name="plugin"),
                ),
                ("enabled", models.BooleanField(default=True, verbose_name="enabled")),
                (
                    "updated_at",
                    models.DateTimeField(auto_now=True, verbose_name="updated at"),
                ),
            ],
            options={
                "verbose_name": "plugin state",
                "verbose_name_plural": "plugin states",
                "ordering": ["plugin_name"],
            },
        ),
    ]