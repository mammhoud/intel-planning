from django.conf import settings
from django.db import models


class Comment(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("hidden", "Hidden"),
    ]

    research = models.ForeignKey(
        "research.Research", on_delete=models.CASCADE, related_name="comments"
    )
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="replies"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    author_name = models.CharField(max_length=120, blank=True)
    author_email = models.EmailField(blank=True)
    author_avatar = models.CharField(max_length=500, blank=True)
    content = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    rating = models.PositiveIntegerField(default=0)
    total_votes = models.PositiveIntegerField(default=0)
    total_replies = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    moderated_at = models.DateTimeField(null=True, blank=True)
    moderated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="comments_moderated",
    )
    moderation_note = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["research", "status", "created_at"]),
            models.Index(fields=["parent"]),
        ]
        verbose_name = "Comment"
        verbose_name_plural = "Comments"

    def __str__(self):
        return f"Comment on {self.research.title} by {self.author_name or 'Anonymous'}"

    @property
    def is_approved(self):
        return self.status == "approved"

    @property
    def is_thread(self):
        return self.parent is None


class CommentVote(models.Model):
    VOTE_CHOICES = [("up", "Up"), ("down", "Down")]

    comment = models.ForeignKey(
        Comment, on_delete=models.CASCADE, related_name="votes"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    vote = models.CharField(max_length=4, choices=VOTE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["comment", "user"]]
        ordering = ["-created_at"]
        verbose_name = "Comment Vote"
        verbose_name_plural = "Comment Votes"

    def __str__(self):
        return f"{self.user} → {self.vote} on comment {self.comment.id}"
