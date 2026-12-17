from django.db import models
from django.conf import settings
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, MultiFieldPanel, InlinePanel
from wagtail.search import index


class ResearchCategory(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default="#25747E")
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]
        verbose_name = "Research Category"
        verbose_name_plural = "Research Categories"

    def __str__(self):
        return self.name


class ResearchTag(models.Model):
    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=80, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Research Tag"
        verbose_name_plural = "Research Tags"

    def __str__(self):
        return self.name


class Research(index.Indexed, models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("review", "Under Review"),
        ("published", "Published"),
        ("archived", "Archived"),
        ("rejected", "Rejected"),
    ]
    VISIBILITY_CHOICES = [
        ("public", "Public"),
        ("members", "Members Only"),
        ("invited", "Invited Only"),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    excerpt = models.TextField(blank=True)
    body = RichTextField(blank=True)
    abstract = models.TextField(blank=True)
    category = models.ForeignKey(
        ResearchCategory, on_delete=models.SET_NULL, null=True, blank=True
    )
    tags = models.ManyToManyField(ResearchTag, blank=True)
    authors = models.TextField(blank=True)
    author_profile = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="research_posts",
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    visibility = models.CharField(
        max_length=20, choices=VISIBILITY_CHOICES, default="public"
    )
    featured = models.BooleanField(default=False)
    cover_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    read_time = models.PositiveIntegerField(default=0)
    total_views = models.PositiveIntegerField(default=0)
    total_votes = models.PositiveIntegerField(default=0)
    total_comments = models.PositiveIntegerField(default=0)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    moderated_at = models.DateTimeField(null=True, blank=True)
    moderated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="research_moderated",
    )
    moderation_note = models.TextField(blank=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]
        verbose_name = "Research"
        verbose_name_plural = "Research"
        indexes = [
            models.Index(fields=["status", "published_at"]),
            models.Index(fields=["category", "status"]),
            models.Index(fields=["title"]),
        ]

    search_fields = [
        index.SearchField("title"),
        index.SearchField("excerpt"),
        index.SearchField("body"),
        index.SearchField("abstract"),
        index.FilterField("status"),
        index.FilterField("category"),
        index.FilterField("authors"),
    ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        # The public research surface is the Astro library at /research/.
        # The Django research route layer was removed on 2026-11-06: its
        # URLconf could not import (no api/models module, no ReadOnlyViewSet),
        # so the "research" URL namespace never existed. There is no public
        # per-publication detail route.
        return "/research/"

    @property
    def is_published(self):
        return self.status == "published"

    @property
    def vote_score(self):
        return self.total_votes


class ResearchViewLog(models.Model):
    research = models.ForeignKey(
        Research, on_delete=models.CASCADE, related_name="view_logs"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    session_id = models.CharField(max_length=128, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-viewed_at"]
        indexes = [models.Index(fields=["research", "viewed_at"])]
        verbose_name = "Research View Log"
        verbose_name_plural = "Research View Logs"

    def __str__(self):
        return f"{self.research.title} — {self.viewed_at}"
