from django.conf import settings
from django.db import models


class Vote(models.Model):
    VOTE_CHOICES = [("up", "Up"), ("down", "Down")]

    research = models.ForeignKey(
        "research.Research", on_delete=models.CASCADE, related_name="votes"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    vote = models.CharField(max_length=4, choices=VOTE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["research", "user"]]
        ordering = ["-created_at"]
        verbose_name = "Research Vote"
        verbose_name_plural = "Research Votes"

    def __str__(self):
        return f"{self.user} → {self.vote} on {self.research.title}"
