from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Research,
    Comment,
    Vote,
    Badge,
    ResearchBadge,
    Application,
    ResearchCategory,
    ResearchTag,
)

User = get_user_model()


class ResearchCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ResearchCategory
        fields = ["id", "name", "slug", "description", "color"]


class ResearchTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResearchTag
        fields = ["id", "name", "slug"]


class ResearchSerializer(serializers.ModelSerializer):
    category = ResearchCategorySerializer(read_only=True)
    tags = ResearchTagSerializer(many=True, read_only=True)
    author = serializers.CharField(source="author_profile.username", read_only=True)
    vote_score = serializers.IntegerField(source="total_votes", read_only=True)
    is_published = serializers.BooleanField(read_only=True)
    is_voted = serializers.SerializerMethodField()

    class Meta:
        model = Research
        fields = [
            "id", "title", "slug", "excerpt", "body", "abstract",
            "category", "tags", "authors", "status", "visibility",
            "featured", "read_time", "total_views", "total_votes",
            "total_comments", "published_at", "created_at", "updated_at",
            "vote_score", "is_published", "is_voted",
        ]
        read_only_fields = [
            "slug", "total_views", "total_votes", "total_comments",
            "published_at", "created_at", "updated_at",
        ]

    def get_is_voted(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return Vote.objects.filter(research=obj, user=request.user).exists()
        return False


class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(read_only=True)
    author_avatar = serializers.CharField(read_only=True)
    total_votes = serializers.IntegerField(read_only=True)
    total_replies = serializers.IntegerField(read_only=True)
    is_approved = serializers.BooleanField(read_only=True)
    is_thread = serializers.BooleanField(read_only=True)
    is_voted = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            "id", "research", "parent", "author", "author_name",
            "author_email", "content", "status", "rating",
            "total_votes", "total_replies", "created_at",
            "is_approved", "is_thread", "is_voted",
        ]
        read_only_fields = ["status", "created_at", "updated_at"]

    def get_is_voted(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            from .models import CommentVote
            return CommentVote.objects.filter(comment=obj, user=request.user).exists()
        return False


class VoteSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Vote
        fields = ["id", "research", "user", "vote", "created_at"]
        read_only_fields = ["created_at"]


class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = ["id", "name", "slug", "description", "badge_type", "icon", "color"]


class ApplicationSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source="user.username", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Application
        fields = [
            "id", "user", "role", "category", "title", "summary",
            "description", "experience_years", "publications_count",
            "affiliations", "contact_email", "portfolio_url",
            "status", "review_note", "created_at", "updated_at",
            "status_display",
        ]
        read_only_fields = ["user", "status", "created_at", "updated_at"]
