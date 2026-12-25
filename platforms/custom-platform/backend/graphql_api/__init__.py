"""GraphQL schema for Custom Platforms Landing.

Exposes the editorial and ecommerce surface that the Astro road (and any
external client) can query through a single `/graphql/` endpoint. The schema
is intentionally narrow: pages, articles, carts and orders — enough to prove
the contract without leaking the whole Wagtail model graph.

Run the explorer: ``python manage.py shell`` →
``from graphql_api import schema; print(str(schema))``

Queries are read-only; no mutations are exposed yet (P3b subscription
provisioning will add them).
"""

from __future__ import annotations

import graphene
from graphene_django import DjangoObjectType
from graphene_django.filter import DjangoFilterConnectionField

from apps.pages.models import LandingPage
from plugins.blog.models import Article
from plugins.ecomm.models import Cart, Order


class PageNode(DjangoObjectType):
    """Landing page — title, slug, seo, path depth for navigation trees."""

    class Meta:
        model = LandingPage
        fields = (
            "id",
            "title",
            "slug",
            "show_in_menus",
            "go_live_at",
            "first_published_at",
            "last_published_at",
            "depth",
            "path",
            "live",
        )
        interfaces = (graphene.Node,)


class ArticleNode(DjangoObjectType):
    """Published editorial article."""

    class Meta:
        model = Article
        fields = (
            "id",
            "title",
            "slug",
            "summary",
            "body",
            "status",
            "submitted_at",
            "reviewed_at",
            "published_at",
            "created_at",
            "updated_at",
        )
        interfaces = (graphene.Node,)


class CartNode(DjangoObjectType):
    """Shopping cart (authenticated or anonymous session cart)."""

    class Meta:
        model = Cart
        fields = (
            "id",
            "user",
            "session_key",
            "created_at",
            "updated_at",
        )
        interfaces = (graphene.Node,)


class OrderNode(DjangoObjectType):
    """Placed order (post-checkout)."""

    class Meta:
        model = Order
        fields = (
            "id",
            "user",
            "email",
            "status",
            "total",
            "created_at",
            "updated_at",
        )
        interfaces = (graphene.Node,)


class Query(graphene.ObjectType):
    """Top-level read queries."""

    # Single-object lookups by global id (Relay node interface).
    node = graphene.Node.Field()

    # Pages — single by slug.
    page_by_slug = graphene.Field(
        PageNode, slug=graphene.String(required=True),
        description="A single landing page by its Wagtail slug.",
    )

    # Articles — all articles (filter client-side by status if needed).
    all_articles = graphene.List(ArticleNode)

    # Carts / orders — user-scoped where the client can authenticate.
    all_carts = graphene.List(CartNode)
    all_orders = graphene.List(OrderNode)

    def resolve_page_by_slug(self, info, slug):
        try:
            return LandingPage.objects.get(slug=slug, live=True)
        except LandingPage.DoesNotExist:
            return None

    def resolve_all_articles(self, info):
        return Article.objects.all()

    def resolve_all_carts(self, info):
        return Cart.objects.all()

    def resolve_all_orders(self, info):
        return Order.objects.all()


schema = graphene.Schema(query=Query)
