from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Research, Comment, Vote, Badge, ResearchBadge, Application
from .serializers import (
    ResearchSerializer,
    CommentSerializer,
    VoteSerializer,
    BadgeSerializer,
    ApplicationSerializer,
)


class ResearchViewSet(viewsets.ModelViewSet):
    queryset = Research.objects.filter(status="published").select_related("category", "author_profile").prefetch_related("tags", "comments__filter(status='approved')", "votes")
    serializer_class = ResearchSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["category", "status", "visibility", "featured"]
    search_fields = ["title", "excerpt", "abstract", "authors"]
    ordering = ["-published_at"]

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def vote(self, request, pk=None):
        research = self.get_object()
        vote_type = request.data.get("vote", "up")
        vote, created = Vote.objects.get_or_create(
            research=research,
            user=request.user,
            defaults={"vote": vote_type},
        )
        if not created and vote.vote != vote_type:
            vote.vote = vote_type
            vote.save()
        return Response({"status": "ok", "vote": vote_type})

    @action(detail=True, methods=["get"])
    def stats(self, request, pk=None):
        research = self.get_object()
        return Response({
            "total_views": research.total_views,
            "total_votes": research.total_votes,
            "total_comments": research.total_comments,
            "read_time": research.read_time,
        })


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.filter(status="approved").select_related("research", "parent", "author")
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["research", "status", "parent"]
    ordering = ["-created_at"]

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def add_vote(self, request, pk=None):
        comment = self.get_object()
        vote_type = request.data.get("vote", "up")
        from .models import CommentVote
        vote, created = CommentVote.objects.get_or_create(
            comment=comment,
            user=request.user,
            defaults={"vote": vote_type},
        )
        if not created and vote.vote != vote_type:
            vote.vote = vote_type
            vote.save()
        return Response({"status": "ok", "vote": vote_type})


class VoteViewSet(viewsets.ModelViewSet):
    queryset = Vote.objects.all()
    serializer_class = VoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def toggle(self, request):
        research_id = request.data.get("research_id")
        vote_type = request.data.get("vote", "up")
        vote, created = Vote.objects.get_or_create(
            research_id=research_id,
            user=request.user,
            defaults={"vote": vote_type},
        )
        if not created and vote.vote != vote_type:
            vote.vote = vote_type
            vote.save()
        return Response({"status": "ok", "vote": vote_type})


class BadgeViewSet(viewsets.ReadOnlyViewSet):
    queryset = Badge.objects.filter(active=True)
    serializer_class = BadgeSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filterset_fields = ["badge_type", "active"]


class ResearchBadgeViewSet(viewsets.ModelViewSet):
    queryset = ResearchBadge.objects.all()
    serializer_class = BadgeSerializer
    permission_classes = [permissions.IsAuthenticated]


class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects.all()
    serializer_class = ApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=["get"])
    def my(self, request):
        applications = self.queryset.filter(user=request.user)
        serializer = self.get_serializer(applications, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def moderate(self, request):
        application_id = request.data.get("application_id")
        recommendation = request.data.get("recommendation", "waitlist")
        try:
            application = Application.objects.get(pk=application_id)
            application.status = recommendation
            application.reviewed_by = request.user
            application.review_note = request.data.get("note", "")
            application.reviewed_at = None
            application.save()
            return Response({"status": "ok", "recommendation": recommendation})
        except Application.DoesNotExist:
            return Response({"error": "Application not found"}, status=status.HTTP_404_NOT_FOUND)
