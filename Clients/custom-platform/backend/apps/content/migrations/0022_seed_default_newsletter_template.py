"""Seed the default newsletter campaign template.

Editors get a ready-made shell in Wagtail on every database (fresh installs
included) instead of an empty template list. Idempotent: re-running restores
the row if it was deleted, and never duplicates it.
"""

from django.db import migrations


def create_default_template(apps, schema_editor):
    NewsletterTemplate = apps.get_model("content", "NewsletterTemplate")
    NewsletterTemplate.objects.get_or_create(
        slug="default",
        defaults={
            "name": "Default campaign",
            "description": "Matte paper + carbon ink shell with a single red CTA.",
            "subject": "{{ site_name }} · {{ campaign_title }}",
            "html_template": "newsletter/email/campaign.html",
            "text_template": "newsletter/email/campaign.txt",
            "is_default": True,
            "is_active": True,
            "sort_order": 0,
        },
    )
    # Enforce a single default even if other rows exist.
    NewsletterTemplate.objects.exclude(slug="default").filter(is_default=True).update(
        is_default=False
    )


def remove_default_template(apps, schema_editor):
    NewsletterTemplate = apps.get_model("content", "NewsletterTemplate")
    NewsletterTemplate.objects.filter(slug="default").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("content", "0021_newsletter_campaigns_and_templates"),
    ]

    operations = [
        migrations.RunPython(create_default_template, remove_default_template),
    ]
