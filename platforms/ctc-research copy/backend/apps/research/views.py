from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.generic import ListView, DetailView
from .models import Research, Comment, Badge, Application, ResearchBadge, Vote
from .forms import CommentForm, ApplicationForm


class ResearchListView(ListView):
    model = Research
    template_name = "research/list.html"
    context_object_name = "researches"
    paginate_by = 20

    def get_queryset(self):
        qs = Research.objects.filter(status="published").select_related("category", "author_profile").prefetch_related("tags")
        category = self.request.GET.get("category")
        if category:
            qs = qs.filter(category__slug=category)
        return qs.order_by("-published_at")


class ResearchDetailView(DetailView):
    model = Research
    template_name = "research/detail.html"
    context_object_name = "research"

    def get_queryset(self):
        return Research.objects.filter(status="published").select_related("category", "author_profile").prefetch_related("tags", "comments__filter(status='approved')", "votes")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["comments"] = self.object.comments.filter(status="approved").select_related("author")[:50]
        context["comment_form"] = CommentForm()
        context["comment_votes"] = {}
        if self.request.user.is_authenticated:
            from .models import CommentVote
            comment_ids = [c.id for c in context["comments"]]
            context["comment_votes"] = dict(
                CommentVote.objects.filter(
                    comment_id__in=comment_ids,
                    user=self.request.user,
                ).values_list("comment_id", "vote")
            )
        return context


@login_required
def add_comment(request, research_slug):
    research = get_object_or_404(Research, slug=research_slug, status="published")
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.research = research
            comment.author = request.user
            comment.author_name = request.user.username
            comment.author_email = request.user.email
            comment.status = "pending"
            comment.save()
            messages.success(request, "Comment submitted for review.")
            return redirect("research:detail", slug=research_slug)
    return redirect("research:detail", slug=research_slug)


@login_required
def vote_research(request, research_id):
    research = get_object_or_404(Research, pk=research_id)
    vote_type = request.POST.get("vote", "up")
    vote, created = Vote.objects.get_or_create(
        research=research,
        user=request.user,
        defaults={"vote": vote_type},
    )
    if not created and vote.vote != vote_type:
        vote.vote = vote_type
        vote.save()
    return JsonResponse({"status": "ok", "vote": vote_type})


@login_required
def apply_research(request):
    if request.method == "POST":
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.status = "submitted"
            application.save()
            messages.success(request, "Application submitted for review.")
            return redirect("research:applications")
    else:
        form = ApplicationForm()
    return render(request, "research/apply.html", {"form": form})


def research_list(request):
    return ResearchListView.as_view()(request)


def research_detail(request, slug):
    return ResearchDetailView.as_view()(request, slug=slug)
