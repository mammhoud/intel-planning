"""Blog views — public read, authenticated submit, moderator approval.

The moderation contract in one place:

* ``submit_article`` — POST only, login required, and ``status`` is forced to
  ``pending`` HERE regardless of any submitted field.
* ``moderate_article`` — POST only, gated by ``can("article.moderate")``
  (the single checker), approve or reject with an optional reason.
* ``article_detail`` — published for everyone; owners and moderators get a
  live preview of their own pending/rejected submissions.
"""

from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Article
from .permissions import can_moderate, can_publish
from .services import submit_article as submit_article_service

# The aggregate mount is a fixed contract (see core.catalogue and the
# root URL conf): public blog lives under /components/blog/. Literal paths
# keep the views independent of the nested include namespaces.
BLOG_BASE = "/components/blog/"


__all__ = [
    "article_detail",
    "article_list",
    "moderation_queue",
    "moderate_article",
    "my_articles",
    "submit_article",
]


def article_list(request):
    """Published articles + the submit form (signed-in users only)."""
    articles = Article.public().select_related("author")
    return render(
        request,
        "blog/article_list.html",
        {
            "articles": articles,
            "can_moderate": can_moderate(request.user),
            "nav_items": None,  # context processor supplies the real nav
        },
    )


def article_detail(request, slug: str):
    """Public detail; owners/moderators preview non-published states."""
    article = get_object_or_404(Article.objects.select_related("author", "reviewer"), slug=slug)
    if article.status != Article.PUBLISHED:
        is_owner = (
            request.user.is_authenticated
            and article.author_id == request.user.pk
        )
        if not (is_owner or can_moderate(request.user)):
            from django.http import Http404

            raise Http404("No article found")
    return render(
        request,
        "blog/article_detail.html",
        {
            "article": article,
            "is_owner": request.user.is_authenticated and article.author_id == getattr(request.user, "pk", None),
            "can_moderate": can_moderate(request.user),
        },
    )


@login_required
def submit_article(request):
    """POST — create an article forced into ``pending`` (never published)."""
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    title = (request.POST.get("title") or "").strip()
    summary = (request.POST.get("summary") or "").strip()
    body = (request.POST.get("body") or "").strip()
    if not title or not body:
        messages.error(request, "Title and body are required.")
        return redirect(BLOG_BASE)

    # Server-side enforcement lives in the service: any ``status`` in the
    # payload is ignored and the article is created forced to ``pending``.
    submit_article_service(
        author=request.user, title=title, summary=summary, body=body,
    )
    messages.success(
        request,
        "Article submitted — a moderator will review it before it is published.",
    )
    return redirect(f"{BLOG_BASE}mine/")


@login_required
def my_articles(request):
    """The signed-in author's own articles with their workflow states."""
    articles = Article.objects.filter(author=request.user)
    return render(
        request,
        "blog/my_articles.html",
        {"articles": articles, "can_moderate": can_moderate(request.user)},
    )


def moderation_queue(request):
    """Pending submissions for moderators (plus recent decisions)."""
    if not can_moderate(request.user):
        from django.http import HttpResponse

        return HttpResponse("Moderation requires the Moderator role.", status=403)
    pending = Article.objects.filter(status=Article.PENDING).select_related("author")
    decided = (
        Article.objects.exclude(status__in=[Article.PENDING, Article.DRAFT])
        .select_related("author", "reviewer")[:25]
    )
    return render(
        request,
        "blog/moderation_queue.html",
        {"pending": pending, "decided": decided},
    )


@login_required
@require_POST
def moderate_article(request, pk: int):
    """Approve / reject — the ONLY server path to ``published``."""
    if not can_moderate(request.user):
        from django.http import HttpResponse

        return HttpResponse("Moderation requires the Moderator role.", status=403)

    article = get_object_or_404(Article, pk=pk)
    action = request.POST.get("action", "")
    if action == "approve":
        article.approve(request.user)
        messages.success(request, f"“{article.title}” published.")
    elif action == "reject":
        article.reject(request.user, (request.POST.get("reason") or "").strip())
        messages.info(request, f"“{article.title}” rejected.")
    else:
        messages.error(request, "Unknown moderation action.")
    return redirect(f"{BLOG_BASE}moderation/")
