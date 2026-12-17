from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import ResearchViewSet, CommentViewSet, VoteViewSet, BadgeViewSet, ApplicationViewSet
from .views import ResearchListView, ResearchDetailView, add_comment, vote_research, apply_research

router = DefaultRouter()
router.register(r'research', ResearchViewSet, basename='research')
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'votes', VoteViewSet, basename='vote')
router.register(r'badges', BadgeViewSet, basename='badge')
router.register(r'applications', ApplicationViewSet, basename='application')

urlpatterns = [
    # API endpoints
    path('api/', include(router.urls)),
    # Web views
    path('', ResearchListView.as_view(), name='research-list'),
    path('<str:slug>/', ResearchDetailView.as_view(), name='research-detail'),
    path('<str:slug>/comment/', add_comment, name='add-comment'),
    path('<str:slug>/vote/', vote_research, name='vote-research'),
    path('apply/', apply_research, name='apply-research'),
]
