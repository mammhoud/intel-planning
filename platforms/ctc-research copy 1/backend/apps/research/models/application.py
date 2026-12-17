from django.conf import settings
from django.db import models


class Application(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("submitted", "Submitted"),
        ("under_review", "Under Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("withdrawn", "Withdrawn"),
    ]
    ROLE_CHOICES = [
        ("researcher", "Researcher"),
        ("reviewer", "Reviewer"),
        ("mentor", "Mentor"),
        ("contributor", "Contributor"),
        ("collaborator", "Collaborator"),
    ]
    CATEGORY_CHOICES = [
        ("clinical", "Clinical Research"),
        ("biostatistics", "Biostatistics"),
        ("evidence", "Evidence Synthesis"),
        ("innovation", "Health Innovation"),
        ("education", "Medical Education"),
        ("policy", "Health Policy"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="applications"
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    title = models.CharField(max_length=255)
    summary = models.TextField()
    description = models.TextField()
    experience_years = models.PositiveIntegerField(default=0)
    publications_count = models.PositiveIntegerField(default=0)
    affiliations = models.CharField(max_length=500, blank=True)
    contact_email = models.EmailField()
    portfolio_url = models.URLField(blank=True)
    supporting_documents = models.FilePathField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="submitted")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="applications_reviewed",
    )
    review_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Application"
        verbose_name_plural = "Applications"
        indexes = [models.Index(fields=["status", "category"])]

    def __str__(self):
        return f"{self.get_role_display()} — {self.title}"

    def get_absolute_url(self):
        # Public applications surface — see Research.get_absolute_url for why
        # the "research" URL namespace is gone.
        return "/research/apply/"


class ApplicationReview(models.Model):
    application = models.ForeignKey(
        Application, on_delete=models.CASCADE, related_name="reviews"
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    rating = models.PositiveIntegerField(default=0)
    recommendation = models.CharField(
        max_length=20,
        choices=[("approve", "Approve"), ("reject", "Reject"), ("waitlist", "Waitlist")],
        default="waitlist",
    )
    comments = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["application", "reviewer"]]
        ordering = ["-created_at"]
        verbose_name = "Application Review"
        verbose_name_plural = "Application Reviews"

    def __str__(self):
        return f"Review of {self.application.title} by {self.reviewer}"
