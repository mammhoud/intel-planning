from django.core.management.base import BaseCommand
from apps.research.models import ResearchBadge, Badge, Application
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Check and assign badges to users based on activity'

    def handle(self, *args, **options):
        awarded = 0
        for user in User.objects.all():
            votes = user.research_votes.count() if hasattr(user, 'research_votes') else 0
            publications = Research.objects.filter(authors__icontains=user.username).count() if hasattr(Research, 'objects') else 0
            comments = Comment.objects.filter(author=user).count() if hasattr(Comment, 'objects') else 0

            badge_slug = None
            if user.is_staff or user.is_superuser:
                badge_slug = 'moderator'
            elif publications >= 5:
                badge_slug = 'published'
            elif publications >= 2:
                badge_slug = 'contributor'
            elif votes >= 20:
                badge_slug = 'voter'
            elif comments >= 10:
                badge_slug = 'expert'

            if badge_slug:
                badge, _ = Badge.objects.get_or_create(slug=badge_slug, defaults={'name': badge_slug.capitalize(), 'active': True})
                ResearchBadge.objects.get_or_create(user=user, badge=badge)
                awarded += 1

        self.stdout.write(self.style.SUCCESS(f'Awarded {awarded} badge(s)'))
