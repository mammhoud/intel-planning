from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.conf import settings
from .models import Research, Comment, Vote, Badge, ResearchBadge, Application


@receiver(post_save, sender=Vote)
def update_research_vote_count(sender, instance, **kwargs):
    research = instance.research
    upvotes = research.votes.filter(vote="up").count()
    downvotes = research.votes.filter(vote="down").count()
    research.total_votes = upvotes - downvotes
    research.save(update_fields=["total_votes"])


@receiver(post_save, sender=Comment)
def update_comment_vote_count(sender, instance, **kwargs):
    if instance.parent:
        instance.parent.total_replies = instance.parent.replies.filter(
            status="approved"
        ).count()
        instance.parent.save(update_fields=["total_replies"])


@receiver(post_save, sender=Comment)
def update_comment_status_on_vote(sender, instance, **kwargs):
    if instance.total_votes >= 10 and instance.status == "pending":
        instance.status = "approved"
        instance.save(update_fields=["status"])


@receiver(post_save, sender=Research)
def update_research_statistics(sender, instance, **kwargs):
    instance.total_comments = instance.comments.filter(status="approved").count()
    instance.total_views = instance.view_logs.count()
    instance.save(update_fields=["total_comments", "total_views"])


@receiver(pre_save, sender=Research)
def set_published_at(sender, instance, **kwargs):
    if instance.status == "published" and not instance.published_at:
        from django.utils import timezone
        instance.published_at = timezone.now()


@receiver(post_save, sender=ResearchBadge)
def check_badge_eligibility(sender, instance, **kwargs):
    user = instance.user
    badge = instance.badge
    user_badges = ResearchBadge.objects.filter(user=user).values_list("badge", flat=True)
    if badge.pk not in user_badges:
        ResearchBadge.objects.get_or_create(user=user, badge=badge)
