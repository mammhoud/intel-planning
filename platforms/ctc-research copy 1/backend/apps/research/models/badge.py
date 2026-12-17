from django.conf import settings
from django.db import models


class Badge(models.Model):
    NAME_CHOICES = [
        ("pioneer", "Pioneer"),
        ("contributor", "Contributor"),
        ("reviewer", "Reviewer"),
        ("mentor", "Mentor"),
        ("expert", "Expert"),
        ("published", "Published Author"),
        ("voter", "Active Voter"),
        ("moderator", "Moderator"),
        ("golden", "Golden Contributor"),
        ("stellar", "Stellar Researcher"),
    ]
    TYPE_CHOICES = [
        ("bronze", "Bronze"),
        ("silver", "Silver"),
        ("gold", "Gold"),
        ("platinum", "Platinum"),
    ]

    name = models.CharField(max_length=80, choices=NAME_CHOICES)
    slug = models.SlugField(max_length=80, unique=True)
    description = models.TextField(blank=True)
    badge_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="bronze")
    icon = models.CharField(max_length=100, blank=True)
    color = models.CharField(max_length=20, default="#25747E")
    min_votes = models.PositiveIntegerField(default=0)
    min_publications = models.PositiveIntegerField(default=0)
    min_comments = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    show_on_profile = models.BooleanField(default=True)
    show_badge = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Badge"
        verbose_name_plural = "Badges"

    def __str__(self):
        return self.get_name_display()


class ResearchBadge(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="badges"
    )
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name="holders")
    awarded_at = models.DateTimeField(auto_now_add=True)
    awarded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="badges_awarded",
    )
    reason = models.TextField(blank=True)

    class Meta:
        unique_together = [["user", "badge"]]
        ordering = ["-awarded_at"]
        verbose_name = "Research Badge"
        verbose_name_plural = "Research Badges"

    def __str__(self):
        return f"{self.user} → {self.badge}"
