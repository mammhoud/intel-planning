"""Blog services — the submission workflow (slug allocation + forced pending).

Business logic that outlived the view: allocating a unique slug and, crucially,
forcing ``pending`` server-side so a crafted POST can never self-publish.
``plugins.blog.views.submit_article`` is now thin presentation over this.
"""

from __future__ import annotations

from django.utils.text import slugify

from .models import Article

__all__ = ["allocate_slug", "submit_article"]


def allocate_slug(title: str) -> str:
    """Return a unique slug for *title* (``-2``, ``-3`` … on collision)."""
    base = slugify(title)[:200] or "article"
    slug = base
    n = 1
    while Article.objects.filter(slug=slug).exists():
        n += 1
        slug = f"{base}-{n}"
    return slug


def submit_article(*, author, title: str, summary: str = "", body: str = "") -> Article:
    """Create an article forced into ``pending`` — the only non-moderator path.

    The ``status`` argument is deliberately absent: the workflow transition is
    owned here, never read from a request payload.
    """
    article = Article.objects.create(
        title=title[:200],
        slug=allocate_slug(title),
        summary=summary[:300],
        body=body,
        author=author,
        status=Article.DRAFT,
    )
    article.submit()  # → pending + submitted_at
    return article
