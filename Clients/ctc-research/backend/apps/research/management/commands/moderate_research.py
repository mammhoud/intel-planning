from django.core.management.base import BaseCommand
from apps.research.models import Research, Comment
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Moderate research posts and comments'

    def add_arguments(self, parser):
        parser.add_argument('--approve-all', action='store_true', help='Approve all pending research')
        parser.add_argument('--reject-draft', action='store_true', help='Reject all drafts')
        parser.add_argument('--user', type=str, help='Filter by username')

    def handle(self, *args, **options):
        qs = Research.objects.filter(status='draft')
        if options['user']:
            qs = qs.filter(author_profile__username=options['user'])

        for research in qs:
            if options['approve_all']:
                research.status = 'published'
                research.moderated_at = research.published_at
                self.stdout.write(f'Approved: {research.title}')
            elif options['reject_draft']:
                research.status = 'rejected'
                self.stdout.write(f'Rejected: {research.title}')
            research.save()

        # Moderate comments
        pending_comments = Comment.objects.filter(status='pending')
        if options['user']:
            pending_comments = pending_comments.filter(author_profile__username=options['user'])
        for comment in pending_comments:
            comment.status = 'approved'
            comment.moderated_at = comment.created_at
            comment.save()

        self.stdout.write(self.style.SUCCESS('Moderation complete'))
