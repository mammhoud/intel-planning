"""Smoke tests for the landing Wagtail pages (rendered through the real stack)."""
import json

from django.core.cache import cache
from django.test import TestCase
from django_fusion.tasks.registry import task_registry
from wagtail.models import Page, Site

from apps.pages.management.commands.seed_pages import Command as SeedCommand
from apps.pages.models import (
    AboutPage,
    BlogPage,
    BlogPostPage,
    BrandPage,
    ContactPage,
    FaqPage,
    FeaturesPage,
    FounderPage,
    HomePage,
    PricingPage,
    PrivacyPage,
    ProductPage,
    ProductsPage,
    ServicesPage,
    StartupPage,
    TeamPage,
)


class ShopEcommTestCase(TestCase):
    """The ecomm storefront: ShopPage render, cart JSON road, checkout capture."""

    @classmethod
    def setUpTestData(cls):
        SeedCommand().handle()

    def _make_product(self, slug: str, price: str = "19.00"):
        from apps.content.models.products import Product

        return Product.objects.create(
            title=f"Test product {slug}",
            slug=slug,
            short_description="A test catalog row.",
            price=price,
            currency="USD",
            is_published=True,
        )

    def test_shop_page_renders_with_catalog(self):
        """The storefront renders hero + the Product snippet grid."""
        product = self._make_product("shop-test-a")
        response = self.client.get("/shop/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Buy the products", response.content)
        self.assertIn(product.title.encode(), response.content)
        # The add form posts straight into the ecomm plugin.
        self.assertIn(f"/components/ecomm/add/{product.pk}/".encode(), response.content)

    def test_shop_fragment_matches_full_page(self):
        """The fragment road serves the same storefront grid as the page."""
        product = self._make_product("shop-test-fragment")
        response = self.client.get("/fragment/pages/shop/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(product.title.encode(), response.content)
        self.assertNotIn(b"<header", response.content)  # fragment = content region only

    def test_astro_shop_fragment_omits_build_time_server_forms(self):
        """Astro owns cart mutations with its island; a build-time CSRF form
        would always 403 against the visitor's session, so the embedded
        fragment must not carry one."""
        product = self._make_product("shop-test-astro")
        response = self.client.get("/fragment/pages/shop/?embed=astro")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b"shop-catalog", response.content)
        self.assertNotIn(f"/components/ecomm/add/{product.pk}/".encode(), response.content)
        self.assertNotIn(b"csrfmiddlewaretoken", response.content)

    def test_shop_api_serves_items_and_empty_cart(self):
        """GET /apis/shop/ — snippet cards + the caller's (empty) cart state."""
        self._make_product("shop-test-api")
        response = self.client.get("/apis/shop/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(any(item["slug"] == "shop-test-api" for item in payload["items"]))
        self.assertEqual(payload["cart"]["count"], 0)
        self.assertEqual(payload["cart"]["lines"], [])

    def test_plugins_api_serves_capability_listing(self):
        """GET /apis/plugins/ — every declared plugin with capabilities."""
        response = self.client.get("/apis/plugins/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["count"], 4)
        names = {p["name"] for p in payload["plugins"]}
        self.assertEqual(names, {"learning", "ecomm", "blog", "portfolio"})
        for p in payload["plugins"]:
            self.assertIn("title", p)
            self.assertIn("icon", p)
            self.assertIn("url_prefix", p)
            self.assertIn("capabilities", p)
            self.assertIn("description", p)
            self.assertIn("enabled", p)
            self.assertIn("root_mounted", p)
        learning = next(p for p in payload["plugins"] if p["name"] == "learning")
        self.assertTrue(learning["root_mounted"])
        self.assertIn("learning", learning["capabilities"])

    def test_cart_json_add_set_remove_roundtrip(self):
        """The JSON cart road mutates the same Cart the plugin views serve."""
        from plugins.ecomm.models import Cart

        product = self._make_product("shop-test-cart", price="25.00")
        # ensure_csrf_cookie primes the session so the cart binds to it.
        self.client.get("/apis/shop/")

        add = self.client.post(
            "/apis/ecomm/cart/",
            data=json.dumps({"action": "add", "product_id": product.pk, "quantity": 2}),
            content_type="application/json",
        )
        self.assertEqual(add.status_code, 200)
        self.assertEqual(add.json()["cart"]["count"], 2)

        setq = self.client.post(
            "/apis/ecomm/cart/",
            data=json.dumps({"action": "set", "product_id": product.pk, "quantity": 3}),
            content_type="application/json",
        )
        self.assertEqual(setq.json()["cart"]["count"], 3)

        # The server-rendered plugin view sees the same cart.
        session = self.client.session.session_key
        cart = Cart.objects.get(session_key=session)
        self.assertEqual(cart.count(), 3)
        self.assertEqual(str(cart.total()), "75.00")

        remove = self.client.post(
            "/apis/ecomm/cart/",
            data=json.dumps({"action": "remove", "product_id": product.pk}),
            content_type="application/json",
        )
        self.assertEqual(remove.json()["cart"]["count"], 0)

    def test_cart_json_unknown_product_is_400(self):
        self.client.get("/apis/shop/")
        response = self.client.post(
            "/apis/ecomm/cart/",
            data=json.dumps({"action": "add", "product_id": 999999}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "unknown_product")

    def test_checkout_json_captures_paid_order_and_clears_cart(self):
        """POST /apis/ecomm/checkout/ — paid Order + emptied cart + receipt."""
        from plugins.ecomm.models import Order

        product = self._make_product("shop-test-checkout", price="40.00")
        self.client.get("/apis/shop/")
        self.client.post(
            "/apis/ecomm/cart/",
            data=json.dumps({"action": "add", "product_id": product.pk, "quantity": 2}),
            content_type="application/json",
        )
        response = self.client.post(
            "/apis/ecomm/checkout/",
            data=json.dumps({"email": "buyer@example.com"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        order = Order.objects.get(pk=payload["order"]["id"])
        self.assertEqual(order.status, Order.PAID)
        self.assertEqual(order.email, "buyer@example.com")
        self.assertEqual(str(order.total), "80.00")
        self.assertEqual(order.payment_provider, "mock")
        self.assertTrue(order.payment_reference.startswith("mock_"))
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(str(order.items.first().unit_price), "40.00")
        self.assertEqual(payload["cart"]["count"], 0)  # cart cleared

        from django.core import mail

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["buyer@example.com"])
        self.assertIn(f"Order #{order.pk}", mail.outbox[0].subject)

    def test_checkout_json_empty_cart_is_400(self):
        self.client.get("/apis/shop/")
        response = self.client.post(
            "/apis/ecomm/checkout/",
            data=json.dumps({"email": "buyer@example.com"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "empty_cart")

    def test_plugin_add_view_and_count_fragment(self):
        """The server-rendered road: plugin add view + badge fragment."""
        product = self._make_product("shop-test-plugin")
        self.client.get("/shop/")  # prime session + CSRF cookie
        token = self.client.cookies["csrftoken"].value
        response = self.client.post(
            f"/components/ecomm/add/{product.pk}/",
            data={"quantity": 1, "next": "/shop/", "csrfmiddlewaretoken": token},
        )
        self.assertEqual(response.status_code, 302)
        count = self.client.get("/components/ecomm/count/")
        self.assertEqual(count.status_code, 200)
        self.assertIn(b"1", count.content)


class FragmentContractTestCase(TestCase):
    """The fragment contract: options, args and context — declared once.

    Covers the surfaces built on ``apps.handlers.fragments``:

    * ``GET /apis/fragments/`` — the payload the Astro shell renders its HTMX
      navigation attributes from and CI validates.
    * ``manage.py fragment_contract --check`` — no drift in the tree.
    * the ``HX-*`` response headers the fragment endpoint echoes.
    * the ``{% hx_nav %}`` template tag (header/footer HTMX attributes).
    * the alternate view argument (``?fragment=about_services``).
    * the shared ``#page-region`` swap target on both roads.
    """

    @classmethod
    def setUpTestData(cls):
        SeedCommand().handle()

    def test_contract_api_publishes_options_args_and_context(self):
        response = self.client.get("/apis/fragments/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["target"], "page-region")
        self.assertEqual(payload["endpoint"], "/fragment/pages/{slug}/")
        self.assertEqual(payload["options"]["swap"], "innerHTML")
        self.assertTrue(payload["options"]["push_url"])
        # Every index route maps to its fragment endpoint. Services is the
        # canonical tree now, so /about/services/ is a redirect (no contract
        # route) and /services/ maps straight to its own fragment endpoint.
        self.assertEqual(payload["routes"]["/"]["endpoint"], "/fragment/pages/home/")
        self.assertEqual(payload["routes"]["/about/"]["endpoint"], "/fragment/pages/about/")
        self.assertNotIn("/about/services/", payload["routes"])
        self.assertEqual(
            payload["routes"]["/services/"]["endpoint"],
            "/fragment/pages/services/",
        )
        names = {fragment["name"] for fragment in payload["fragments"]}
        self.assertTrue({"shop", "brand", "product", "phase", "prompt"} <= names)
        product = next(f for f in payload["fragments"] if f["name"] == "product")
        self.assertEqual(product["args"], ["slug"])
        self.assertIn("page", payload["base_context"])

    def test_contract_has_no_drift(self):
        """`fragment_contract --check` is clean for the seeded tree."""
        from apps.handlers.fragments import contract_problems

        self.assertEqual(contract_problems(), [])

    def test_fragment_endpoint_echoes_contract_headers(self):
        response = self.client.get("/fragment/pages/about/", HTTP_HX_REQUEST="true")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["HX-Reswap"], "innerHTML")
        self.assertEqual(response["HX-Push-Url"], "/about/")
        self.assertEqual(response["X-Fusion-Fragment"], "about")
        # HTMX callers asking for another region are retargeted to the contract
        # region, so a fragment can never land in the wrong swap target.
        retargeted = self.client.get(
            "/fragment/pages/about/",
            HTTP_HX_REQUEST="true",
            HTTP_HX_TARGET="cart-count",
        )
        self.assertEqual(retargeted["HX-Retarget"], "#page-region")

    def test_nav_links_carry_htmx_attributes(self):
        """{% hx_nav %} marks fragment-backed links; externals stay plain."""
        html = self.client.get("/about/").content.decode()
        self.assertIn('hx-get="/fragment/pages/about/"', html)
        self.assertIn('hx-target="#page-region"', html)
        self.assertIn('hx-push-url="/about/"', html)
        self.assertIn("data-fusion-nav", html)
        self.assertNotIn('hx-get="https', html)

    def test_retired_fragment_name_falls_back_gracefully(self):
        """The retired ``about_services`` name must degrade, not 404.

        Stale HTMX targets and bookmarked fragment URLs still carry
        ``?fragment=about_services``; an unknown name falls back to the page's
        canonical spec, so the response is byte-identical to a plain request.
        """
        default = self.client.get("/fragment/pages/services/").content.decode()
        stale = self.client.get(
            "/fragment/pages/services/?fragment=about_services"
        ).content.decode()
        self.assertEqual(default, stale)

    def test_about_services_redirects_to_services(self):
        """/about/services/ permanently redirects to the canonical tree."""
        response = self.client.get("/about/services/")
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/services/")

    def test_brand_fragment_uses_the_brand_template(self):
        response = self.client.get("/fragment/pages/brand/", HTTP_HX_REQUEST="true")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'data-fragment="brand"', response.content)
        self.assertEqual(response["X-Fusion-Fragment"], "brand")

    def test_shared_page_region_on_both_roads(self):
        full = self.client.get("/about/").content.decode()
        self.assertIn('id="page-region"', full)
        fragment = self.client.get("/fragment/pages/about/").content.decode()
        self.assertIn('id="page-content"', fragment)
        self.assertIn("data-fusion-title=", fragment)
        self.assertIn('data-fusion-path="/about/"', fragment)

    def test_fragment_context_matches_full_document(self):
        """One context builder — subnav + breadcrumbs render on both roads."""
        full = self.client.get("/about/team/").content.decode()
        fragment = self.client.get("/fragment/pages/team/").content.decode()
        for marker in ('aria-label="About subpages"', 'aria-label="Breadcrumb"'):
            self.assertIn(marker, full)
            self.assertIn(marker, fragment)


def run_navigation_seed(*, reset: bool = False):
    """Run the seed_navigation command in-process (shared by the tests)."""
    from apps.content.management.commands.seed_navigation import Command

    Command().handle(reset=reset)


class LandingPagesTestCase(TestCase):
    """Seed the tree and assert every landing page renders with its hero."""

    @classmethod
    def setUpTestData(cls):
        SeedCommand().handle()

    def setUp(self):
        # /api/newsletter/subscribe/ is throttled through the shared cache;
        # this class posts several times, so start each test with a clean count.
        cache.clear()

    def _seed_social_providers(self):
        """Create the GitHub/Google SocialApp rows the login modal renders.

        ``seed_pages`` only creates a SocialApp when the matching
        ``GITHUB_CLIENT_ID``/``GOOGLE_CLIENT_ID`` env vars are set, so the
        markup tests below would depend on the runner's environment to see the
        social login buttons.  A SocialApp must also be attached to the current
        site before ``{% get_providers %}`` reports it.
        """
        from allauth.socialaccount.models import SocialApp
        from django.contrib.sites.shortcuts import get_current_site

        site = get_current_site(self.client.get("/").wsgi_request)
        for provider_id, name in (("github", "GitHub"), ("google", "Google")):
            app, _created = SocialApp.objects.get_or_create(
                provider=provider_id,
                defaults={
                    "name": name,
                    "client_id": f"{provider_id}-client-id",
                    "secret": f"{provider_id}-secret",
                },
            )
            app.sites.add(site)

    def test_all_pages_render(self):
        # Hero titles are stored WITHOUT the accent word — both render roads
        # (Astro Hero.astro and content/blocks/hero.html) render ``title`` +
        # ``accent`` separately, so the stored titles must stay free of the
        # accent phrase.
        expected_hero = {
            "/": b"Business events, built around",
            "/about/": b"Events people remember",
            "/services/": b"Conferences, webinars and award nights",
            "/products/": b"Tools we run the room on",
            "/services/benefits/": b"What the platform includes",
            "/conferences/": b"A single-track day worth the travel.",
            "/webinars/": b"The webinar library",
            "/award-nights/": b"The night the season ends on.",
            "/blog/": b"Ideas from real launches",
            "/pricing/": b"Pricing",
            "/contact/": b"Get in touch",
            "/faq/": b"Frequently Asked Questions",
            "/privacy/": b"Privacy Policy",
        }
        for path, hero in expected_hero.items():
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200, path)
                self.assertIn(hero, response.content)

    def test_courses_api_serves_published_home_catalog(self):
        """The homepage course cards come from the published learning catalog."""
        from django.contrib.auth import get_user_model
        from plugins.learning.models import Course, Lesson, Module

        instructor = get_user_model().objects.create_user(
            username="course-instructor",
            email="course-instructor@example.com",
        )
        published = Course.objects.create(
            title="Build a calm product",
            short_description="A practical path from idea to release.",
            instructor=instructor,
            is_published=True,
            is_featured=True,
            duration_hours="2.5",
        )
        module = Module.objects.create(course=published, title="Start", order=1)
        Lesson.objects.create(module=module, title="Ship", order=1, is_active=True)
        Course.objects.create(
            title="Draft course",
            short_description="Not public yet.",
            instructor=instructor,
            is_published=False,
        )

        response = self.client.get("/apis/courses/")
        self.assertEqual(response.status_code, 200)
        courses = response.json()["courses"]
        self.assertEqual([course["slug"] for course in courses], [published.slug])
        self.assertEqual(courses[0]["lesson_count"], 1)
        self.assertEqual(courses[0]["href"], published.get_absolute_url())
        self.assertTrue(courses[0]["is_featured"])

        # The home entry no longer carries a course preview — the dedicated
        # /webinars/ library is the single learning destination (a
        # preview here would duplicate the same section on the live home page).
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertNotContains(home, "Learn by shipping.")
        self.assertNotContains(home, "LEARNING / PUBLIC CATALOG")
        self.assertNotContains(home, "Build a calm product")
        self.assertNotContains(home, "This page is the framework")
        self.assertNotContains(home, "No React, no Vue, no Svelte")

    def test_home_is_focused_entry(self):
        """Home renders hero + CTA + ONE learning teaser; the full course
        preview and section stack stay off the entry.

        The full course preview was removed (2026-08-12): the /webinars/
        workshops page is the single workshop destination. The home carries a
        single ``[ WORKSHOPS / PREVIEW ]`` link card instead — distinct
        kicker, no course grid — so the learning section can never appear
        twice on the page (static Astro road + Django fragment road).
        """
        response = self.client.get("/")
        self.assertIn(b"Business events, built around", response.content)
        self.assertIn(b"The best rooms are the ones people come back to", response.content)
        # Exactly one teaser card, pointing at the workshops calendar.
        self.assertEqual(response.content.count(b"[ WEBINARS / LIBRARY ]"), 1)
        self.assertIn(b'class="card learning-teaser reveal"', response.content)
        self.assertIn(b'href="/webinars/"', response.content)
        self.assertNotIn(b"Learn by shipping.", response.content)
        self.assertNotIn(b"LEARNING / PUBLIC CATALOG", response.content)
        for moved in (
            b"Built for steady growth",
            b"The details that make a service usable",
            b"Designed around the people using it",
            b"Simple, transparent pricing",
            b"Frequently asked questions",
        ):
            self.assertNotIn(moved, response.content)

        # The data-API road carries the same single teaser so the client
        # renderer (alpine.js renderDataRoad) draws exactly one card.
        home_data = self.client.get("/apis/pages/home/").json()
        self.assertEqual(home_data["learning_teaser"]["kicker"], "[ WEBINARS / LIBRARY ]")
        self.assertEqual(home_data["learning_teaser"]["href"], "/webinars/")

    def test_about_carries_full_document(self):
        """About renders the whole stack: mission, stats, founder features, pricing, testimonials, cta.

        Pricing moved onto About (from the home page) and the feature grid was
        reframed around the founder + company; the generic FAQ stays on /faq/.
        """
        response = self.client.get("/about/")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"Built for steady growth",
            b"Built by one engineer, for real teams",
            b"Designed around the people using it",
            b"What a seat, a table and a season cost",
            b"Three ways to be in the room",
            b"The tools are priced per plan on their own catalogue pages",
            b"Built in the open, shipped as HTML",
            b"Meet the team",
        ):
            self.assertIn(marker, response.content)
        self.assertNotIn(b"Starter", response.content)
        self.assertNotIn(b"Up to 3 courses", response.content)
        self.assertNotIn(b"Community support", response.content)
        self.assertNotIn(b"Frequently asked questions", response.content)

        pricing = self.client.get("/apis/pages/about/").json()["pricing"][0]
        self.assertEqual(
            [tier["name"] for tier in pricing["tiers"]],
            ["Single seat", "Table of ten", "Season pass"],
        )
        self.assertIn("The tools are priced per plan", pricing["description"])
        self.assertIn("a table of ten", pricing["description"])

    def test_team_subpage_renders(self):
        """About → Team (/about/team/) renders the member cards + social links."""
        response = self.client.get("/about/team/")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"The people in the room",
            b"Mahmoud",
            b"Founder &amp; programme lead",
            b"Who does what",
            b"linkedin.com/in/mammhoud",
        ):
            self.assertIn(marker, response.content)
        # The team API carries the members with their links.
        data = self.client.get("/apis/pages/team/").json()
        members = data.get("team", [])
        self.assertTrue(members)
        self.assertEqual(members[0]["name"], "Mahmoud")
        self.assertEqual(members[0]["role"], "Founder & programme lead")

    def test_founder_subpage_renders(self):
        """About → Founder (/about/founder/) renders the engineer story + stack + skills."""
        response = self.client.get("/about/founder/")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"Mahmoud",
            b"Founder and programme lead",
            b"What the programme runs on",
            b"Four habits that show up in every event",
            b"Bring a question worth a room",
            b"django-fusion",
        ):
            self.assertIn(marker, response.content)
        # The founder API carries the tech stack + skills grid.
        data = self.client.get("/apis/pages/founder/").json()
        self.assertEqual(data["type"], "FounderPage")
        self.assertIn("Programme planning", data.get("tech", []))
        self.assertTrue(data.get("features"))

    def test_startup_subpage_renders(self):
        """About → Startup (/about/startup/) renders the timeline + stats."""
        response = self.client.get("/about/startup/")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"The story",
            b"From one room to a season",
            "2019–2021".encode(),
            "2022 · The first conference".encode(),
            "2024 · The awards".encode(),
            b"The story in numbers",
        ):
            self.assertIn(marker, response.content)
        # The startup API carries the timeline steps + stats.
        data = self.client.get("/apis/pages/startup/").json()
        self.assertEqual(data["type"], "StartupPage")
        self.assertTrue(data.get("process"))
        self.assertTrue(data.get("stats"))

    def test_products_and_features_carry_full_document(self):
        """Products + Features render the full stack like About: stats, features, testimonials, cta."""
        for path in ("/products/", "/services/benefits/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200, path)
                for marker in (
                    b"Built for steady growth",
                    b"Built by one engineer, for real teams",
                    b"Designed around the people using it",
                    b"Built in the open, shipped as HTML",
                ):
                    self.assertIn(marker, response.content)
                # Generic FAQ moved to the dedicated /faq/ page.
                self.assertNotIn(b"Frequently asked questions", response.content)

    def test_projects_redirects_permanently_to_products(self):
        """Projects merged into Products — /projects/ is a permanent redirect and is not in the nav."""
        response = self.client.get("/projects/")
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/products/")
        # The merged catalog carries the product cards (projects grid folded in).
        data = self.client.get("/apis/pages/products/").json()
        slugs = [p["slug"] for p in data.get("products", [])]
        self.assertIn("signalroom", slugs)
        self.assertIn("seatmap", slugs)
        self.assertNotIn("structa-lms", slugs)  # retired platform products
        # No Projects item in the nav (API or HTML).
        nav = self.client.get("/apis/navigation/").json()
        self.assertNotIn("Projects", [item["label"] for item in nav["nav_items"]])
        home_content = self.client.get("/").content.decode()
        self.assertNotIn('href="/projects/"', home_content)

    def test_products_fragment_serves_content_region_with_cards(self):
        """HTMX request for /products/ returns the fragment including the product cards + project grid."""
        response = self.client.get("/products/", HTTP_HX_REQUEST="true")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["HX-Reswap"], "innerHTML")
        self.assertIn(b'id="page-content"', response.content)
        self.assertIn(b"Signalroom", response.content)
        self.assertNotIn(b"<html", response.content)
        self.assertNotIn(b"site-header", response.content)

    def test_home_fragment_has_no_course_preview(self):
        """The direct HTMX home fragment carries the ONE learning teaser card
        (same partial as the full page, so plain loads and HTMX swaps can
        never drift) and no duplicate course-preview grid."""
        from django.contrib.auth import get_user_model
        from plugins.learning.models import Course

        instructor = get_user_model().objects.create_user(
            username="fragment-course-instructor",
            email="fragment-course-instructor@example.com",
        )
        Course.objects.create(
            title="Build a calm product",
            short_description="A practical path from idea to release.",
            instructor=instructor,
            is_published=True,
            is_featured=True,
        )
        response = self.client.get("/fragment/pages/home/", HTTP_HX_REQUEST="true")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.count(b"[ WEBINARS / LIBRARY ]"), 1)
        self.assertIn(b'href="/webinars/"', response.content)
        self.assertNotContains(response, "Learn by shipping.")
        self.assertNotContains(response, "LEARNING / PUBLIC CATALOG")
        self.assertNotContains(response, "Build a calm product")
        self.assertNotContains(response, "This page is the framework")

    def test_direct_page_fragment_api_is_content_only(self):
        """The Astro LiveFragment endpoint returns Django content, never a document shell."""
        response = self.client.get("/fragment/pages/products/", HTTP_HX_REQUEST="true")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="page-content"', response.content)
        self.assertIn(b"Signalroom", response.content)
        self.assertNotIn(b"<!doctype", response.content.lower())
        self.assertNotIn(b"<html", response.content.lower())
        self.assertNotIn(b"site-header", response.content)

        missing = self.client.get("/fragment/pages/does-not-exist/", HTTP_HX_REQUEST="true")
        self.assertEqual(missing.status_code, 404)

    def test_page_fragment_api_streams_sse_without_fallback(self):
        """The single fragment source also streams over SSE when requested.

        ``Accept: text/event-stream`` returns a ``text/event-stream`` body with
        one ``fragment`` event carrying the same content region the HTMX road
        swaps in — backend HTML is the single source, no client fallback.
        """
        response = self.client.get(
            "/fragment/pages/about/", HTTP_ACCEPT="text/event-stream"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/event-stream")
        body = b"".join(response.streaming_content).decode()
        self.assertIn("event: fragment", body)
        self.assertIn("data: ", body)
        # Complete component region (not a JSON blob, not an Astro shell).
        self.assertIn("page-content", body)
        self.assertNotIn("<html", body.lower())
        self.assertNotIn("site-header", body)

    def test_page_list_api_skips_orphaned_pages(self):
        """The page list API must survive a page whose specific class is unresolvable.

        Orphaned/stale content types (removed models or old seeds) used to crash
        the whole /apis/pages/ endpoint — the frontend then silently built zero
        dynamic pages. Guarded pages are skipped, not fatal.
        """
        from django.contrib.contenttypes.models import ContentType
        from wagtail.models import Page

        data = self.client.get("/apis/pages/").json()
        self.assertGreater(data["total"], 0)
        slugs = {p["slug"] for p in data["pages"]}
        self.assertIn("products", slugs)
        self.assertIn("signalroom", slugs)

        # Simulate an orphan: detach the "privacy" page's content type so its
        # specific class can no longer resolve (models removed in a migration
        # leave exactly this state behind), then confirm the API still lists
        # every other page instead of returning an empty list.
        privacy = Page.objects.get(slug="privacy")
        stale_ct, _ = ContentType.objects.get_or_create(
            app_label="pages", model="removedmodel"
        )
        original_ct = privacy.content_type
        privacy.content_type = stale_ct
        privacy.save()
        try:
            data = self.client.get("/apis/pages/").json()
        finally:
            privacy.content_type = original_ct
            privacy.save()
        self.assertGreater(data["total"], 0)
        self.assertNotIn("privacy", {p["slug"] for p in data["pages"]})
        self.assertIn("signalroom", {p["slug"] for p in data["pages"]})

    def test_edition_preview_uses_shared_slug_normalization(self):
        """Backend preview links resolve the same normalized edition slugs as Astro."""
        for edition, name in (("room", "Room"), ("hall", "Hall"), ("festival", "Festival")):
            with self.subTest(edition=edition):
                response = self.client.get(f"/products/signalroom/preview/{edition}/")
                self.assertEqual(response.status_code, 200)
                self.assertIn(name.encode(), response.content)

        self.assertEqual(
            self.client.get("/products/signalroom/preview/not-an-edition/").status_code,
            404,
        )

    def test_edition_cards_link_to_edition_previews(self):
        """Edition cards on the product page link to /products/<slug>/preview/<edition>/."""
        response = self.client.get("/products/signalroom/")
        self.assertEqual(response.status_code, 200)
        for edition in ("room", "hall", "festival"):
            self.assertIn(
                f"/products/signalroom/preview/{edition}/".encode(),
                response.content,
            )

    def test_pricing_page_links_edition_previews(self):
        """Every pricing tab edition card carries a preview link."""
        response = self.client.get("/pricing/")
        self.assertEqual(response.status_code, 200)
        # One tab per tool in the catalogue, each linking to its detail page.
        for slug in ("signalroom", "runbook", "seatmap", "debrief"):
            self.assertIn(f"/products/{slug}/".encode(), response.content)
        self.assertIn(b"Signalroom", response.content)
        self.assertIn(b"Seatmap", response.content)

    def test_pricing_on_about_and_dedicated_page(self):
        """The ticket/table/season pricing section moved onto About AND lives on /pricing/."""
        response = self.client.get("/about/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="pricing"', response.content)
        self.assertIn(b"What a seat, a table and a season cost", response.content)
        # The dedicated pricing page still has the section (not removed).
        pricing_response = self.client.get("/pricing/")
        self.assertIn(b'id="pricing"', pricing_response.content)

    def test_admin_login_reachable(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)

    def test_allauth_headless_api_reachable(self):
        """The allauth headless API is wired: config + session report the flows."""
        response = self.client.get("/api/auth/browser/v1/config")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["status"], 200)
        self.assertIn("email", payload["data"]["account"]["login_methods"])

        # Anonymous session → 401 with login/signup flows (the modal shows).
        response = self.client.get("/api/auth/browser/v1/auth/session")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["meta"]["is_authenticated"], False)

    def test_allauth_login_flow(self):
        """A real login round-trip: create a user, POST credentials, get a session."""
        from allauth.account.models import EmailAddress
        from django.contrib.auth import get_user_model

        User = get_user_model()
        user = User.objects.create_user("demo@custom-platform.com", "demo@custom-platform.com", "pass-1234")
        # Mandatory email verification — the login only passes for a verified address.
        EmailAddress.objects.create(
            user=user, email="demo@custom-platform.com", verified=True, primary=True
        )
        response = self.client.post(
            "/api/auth/browser/v1/auth/login",
            data='{"email": "demo@custom-platform.com", "password": "pass-1234"}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200, response.content[:300])
        payload = response.json()
        self.assertEqual(payload["status"], 200)
        self.assertTrue(payload["data"]["user"]["email"], "demo@custom-platform.com")

        # Session now authenticated.
        session = self.client.get("/api/auth/browser/v1/auth/session")
        self.assertEqual(session.status_code, 200)
        self.assertTrue(session.json()["meta"]["is_authenticated"])

        # Logout (DELETE on the session endpoint) clears the session — the
        # response is the anonymous 401 (post-logout user is anonymous).
        logout = self.client.delete("/api/auth/browser/v1/auth/session")
        self.assertEqual(logout.status_code, 401)
        session = self.client.get("/api/auth/browser/v1/auth/session")
        self.assertEqual(session.status_code, 401)

    def test_login_modal_in_page_markup(self):
        """The backend header carries a Log In button wired to the login modal."""
        self._seed_social_providers()
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Log In", response.content)
        self.assertIn(b"fusion:open-login", response.content)
        self.assertIn(b"api/auth/browser/v1/auth/login", response.content)
        self.assertIn(b"GitHub", response.content)
        self.assertIn(b"Google", response.content)

    def test_aha_cdn_pins_match_the_frontend_installs(self):
        """The Django road's CDN fallback pins the versions the Astro road installs.

        A version skew between the two roads makes a fix that verifies on one
        road fail silently on the other, so the pins in ``pages/base.html`` are
        read from ``frontend/package.json``'s installed versions (the same ones
        ``@astrojs/alpinejs`` boots on the Astro road).
        """
        import json
        from pathlib import Path

        from django.conf import settings as django_settings

        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

        installed = {}
        package_dir = Path(django_settings.BASE_DIR) / "frontend" / "node_modules"
        for package in ("alpinejs", "htmx.org", "@alpinejs/collapse", "@alpinejs/intersect"):
            manifest = package_dir / package / "package.json"
            if not manifest.is_file():
                self.skipTest(f"{package} is not installed in frontend/node_modules")
            installed[package] = json.loads(manifest.read_text())["version"]

        for package, version in installed.items():
            expected = f"{package}@{version}".encode()
            self.assertIn(
                expected,
                response.content,
                f"pages/base.html must pin {package}@{version} so both roads run one version",
            )

    def test_x_show_hidden_document_fallback_is_installed(self):
        """"The frame-starvation shim ships in the document (both roads need it)."""
        response = self.client.get("/")
        self.assertIn(b"_x_toggleAndCascadeWithTransitions", response.content)
        # The installer must capture an already-assigned implementation rather
        # than dropping it — see the regression note in hidden-show.ts.
        self.assertIn(b"var existing = window.Element.prototype", response.content)

    def test_login_and_language_controls_in_page_markup(self):
        """The backend road exposes working auth and language controls."""
        self._seed_social_providers()
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Log In", response.content)
        self.assertIn(b"fusion:open-login", response.content)
        self.assertIn(b"api/auth/browser/v1/auth/login", response.content)
        self.assertIn(b"Change language", response.content)
        self.assertIn(b"data-fusion-i18n=\"nav_login\"", response.content)
        self.assertIn(b"Svenska", response.content)
        self.assertIn(b"/accounts/password/reset/", response.content)
        # The account dropdown is anchored to its trigger, and its plugin-aware
        # entries are authenticated-only — an anonymous page carries the menu
        # shell but no module links (those are asserted in
        # plugins/core/tests_profile_modules.py).
        self.assertIn(b"data-fusion-account-menu", response.content)
        self.assertNotIn(b"data-fusion-module=", response.content)
        # Social buttons (GitHub + Google) are rendered.
        self.assertIn(b"GitHub", response.content)
        self.assertIn(b"Google", response.content)

    def test_home_arabic_overlay_merges_and_falls_back(self):
        """The seeded Arabic Home overlay merges over the canonical page.

        The overlay is intentionally partial (hero + CTA keys): translated
        keys serve Arabic copy with ``translation_source == "model"``, while
        every other key keeps serving the canonical English content through
        the same response — the fallback contract editors rely on.
        """
        from apps.content.models.translations import PageTranslation

        arabic = self.client.get("/apis/pages/home/?lang=ar")
        self.assertEqual(arabic.status_code, 200)
        payload = arabic.json()

        # A real overlay exists for Arabic (the register's C1 evidence).
        self.assertEqual(
            PageTranslation.objects.filter(language="ar").count(),
            1,
            "the seed must ship exactly one authored Arabic overlay",
        )
        self.assertEqual(payload["translation_source"], "model")
        self.assertEqual(payload["translation_language"], "ar")
        self.assertEqual(payload["language"], "ar")

        # Translated keys carry Arabic copy.
        self.assertEqual(payload["title"], "الرئيسية")
        self.assertEqual(payload["hero"]["title"], "فعاليات أعمال تُبنى حول")
        self.assertEqual(payload["hero"]["accent"], "الناس")
        self.assertEqual(payload["hero"]["primary_cta"]["label"], "شاهد الجلسات القادمة")
        self.assertEqual(payload["cta"]["title"], "أفضل القاعات هي التي يعود الناس إليها")

        # Untranslated keys fall back to the canonical English content.
        self.assertTrue(payload["blog"])
        self.assertNotIn("hero", payload.get("learning_teaser", {}) or {})
        self.assertIn(payload["hero"]["primary_cta"]["href"], ("/webinars/",))

        # English is unchanged, and the Django road renders the document RTL.
        english = self.client.get("/apis/pages/home/?lang=en").json()
        self.assertEqual(english["hero"]["title"], "Business events, built around")
        rtl = self.client.get("/", HTTP_COOKIE="django_language=ar")
        self.assertIn(b'<html lang="ar" dir="rtl"', rtl.content)
        self.assertIn("فعاليات أعمال تُبنى حول".encode(), rtl.content)

    def test_english_arabic_content_api_and_fallback(self):
        """Arabic model overlays merge over canonical Wagtail content."""
        from apps.content.models.translations import PageTranslation

        arabic = self.client.get("/apis/pages/about/?lang=ar")
        self.assertEqual(arabic.status_code, 200)
        payload = arabic.json()
        self.assertEqual(payload["language"], "ar")
        self.assertEqual(
            payload["available_languages"],
            ["en", "ar", "sv", "fr", "de", "es", "pt"],
        )
        # Translations are editor-managed: with no overlay the Arabic request
        # serves the canonical events page through the fallback contract.
        self.assertEqual(payload["title"], "About Us")
        self.assertEqual(
            payload["hero"]["title"], "Events people remember, and awards worth keeping"
        )
        self.assertTrue(payload["stats"])
        self.assertEqual(payload["translation_source"], "canonical")
        self.assertEqual(payload["translation_language"], "en")

        english = self.client.get("/apis/pages/about/?lang=en")
        self.assertEqual(english.status_code, 200)
        self.assertEqual(english.json()["language"], "en")
        self.assertEqual(english.json()["title"], AboutPage.objects.first().title)
        self.assertEqual(english.json()["translation_language"], "en")

        languages = self.client.get("/apis/content/languages/").json()
        self.assertEqual(
            [item["code"] for item in languages["languages"]],
            ["en", "ar", "sv", "fr", "de", "es", "pt"],
        )
        self.assertEqual(languages["coverage"]["ar"], PageTranslation.objects.filter(language="ar").count())

    def test_site_languages_are_seeded_and_served(self):
        """The SiteLanguage catalog is seeded idempotently and drives the API."""
        from apps.content.models.languages import SiteLanguage

        # All seven offered languages exist as seeded snippet rows.
        self.assertEqual(SiteLanguage.objects.count(), 7)
        active = list(SiteLanguage.active().values_list("code", flat=True))
        self.assertEqual(active, ["en", "ar", "sv", "fr", "de", "es", "pt"])

        # Swedish is active and carries its native name + flag for the switcher.
        sv = SiteLanguage.objects.get(code="sv")
        self.assertTrue(sv.is_active)
        self.assertEqual(sv.native_name, "Svenska")
        self.assertEqual(sv.flag, "🇸🇪")

        # The API serves the seeded catalog with UI chrome metadata.
        data = self.client.get("/apis/content/languages/").json()
        self.assertEqual(data["ui_languages"], ["en", "ar", "sv", "fr", "de", "es", "pt"])
        by_code = {item["code"]: item for item in data["languages"]}
        self.assertEqual(by_code["ar"]["dir"], "rtl")
        self.assertEqual(by_code["ar"]["native"], "العربية")
        self.assertEqual(by_code["sv"]["flag"], "🇸🇪")

        # Seeding is idempotent — a second run creates no duplicates.
        SeedCommand().handle()
        self.assertEqual(SiteLanguage.objects.count(), 7)

        # Re-running with --force refreshes metadata without adding rows.
        # (``handle()`` resets ``self.force`` from the CLI options, so the
        # real --force path is exercised via call_command.)
        from django.core.management import call_command

        call_command("seed_pages", force=True)
        self.assertEqual(SiteLanguage.objects.count(), 7)
        self.assertEqual(SiteLanguage.objects.get(code="de").flag, "🇩🇪")

    def test_webinars_in_header_and_blog_is_link_only(self):
        """Webinars is a nav destination; a childless item is not a dropdown."""
        html = self.client.get("/").content.decode()
        self.assertIn('href="/webinars/"', html)
        # Blog has no children, so it must render as a plain link — not wrapped
        # in the dropdown container (whose toggle() preventDefaults navigation).
        self.assertNotIn('data-nav-dropdown="blog"', html)

    def test_footer_default_groups_include_events(self):
        """The shipped (unseeded) footer carries the events destinations."""
        from apps.content.context_processors import _DEFAULT_FOOTER_GROUPS

        hrefs = [
            link["href"]
            for group in _DEFAULT_FOOTER_GROUPS
            for link in group["links"]
        ]
        for href in ("/webinars/", "/award-nights/", "/services/"):
            self.assertIn(href, hrefs)

    def test_navigation_children_feed_dropdowns(self):
        """Nav items with subpages carry a children list for the hover dropdown."""
        nav = self.client.get("/apis/navigation/").json()
        by_href = {item["href"]: item for item in nav["nav_items"]}

        # About → curated children (team/founder/startup routes). Services is
        # deliberately absent — it moved to the canonical /services/ tree.
        about = by_href["/about/"]
        self.assertEqual(
            [c["href"] for c in about["children"]],
            ["/about/team/", "/about/founder/", "/about/startup/"],
        )
        self.assertEqual(about["children"][0]["label"], "Team")
        self.assertNotIn("/about/services/", [c["href"] for c in about["children"]])

        # Tools → the four tool product pages.
        tools = by_href["/products/"]
        tool_hrefs = [c["href"] for c in tools["children"]]
        for slug in ("signalroom", "runbook", "seatmap", "debrief"):
            self.assertIn(f"/products/{slug}/", tool_hrefs)

        # Webinars is a header destination and renders as a flat link
        # (/courses/ retired in W1 and 301s here).
        self.assertIn("/webinars/", by_href)
        self.assertEqual(by_href["/webinars/"]["label"], "Webinars")
        self.assertEqual(by_href["/webinars/"]["children"], [])

        # Services → the three event service lines, benefits, and the
        # programme phases, which are real pages in the tree.
        services = by_href["/services/"]
        service_hrefs = [c["href"] for c in services["children"]]
        for href in ("/conferences/", "/webinars/", "/award-nights/"):
            self.assertIn(href, service_hrefs)
        self.assertIn("/services/benefits/", service_hrefs)
        self.assertTrue(
            [h for h in service_hrefs if h.startswith("/services/phases/")],
            "programme phases should appear as Services children",
        )
        self.assertNotIn("/about/services/", service_hrefs)

        # Blog is a link-only nav item. Its posts are children in the page tree
        # but must NOT populate a dropdown, so it renders as a flat link.
        blog = by_href["/blog/"]
        self.assertEqual(blog["children"], [])

        # Home is the landing page, not a header item.
        self.assertNotIn("/", by_href)

        # Leaf pages (pricing, contact) have no dropdown.
        for href in ("/pricing/", "/contact/"):
            self.assertEqual(by_href[href]["children"], [])

    def test_every_header_page_resolves(self):
        """Every top-level header item and dropdown child renders 200.

        Guards against stale menu rows (retired products/services/phases)
        surviving a reseed and shipping a dead link in the header.
        """
        nav = self.client.get("/apis/navigation/").json()
        hrefs: list[str] = []

        def collect(items):
            for item in items:
                href = item.get("href") or ""
                if href.startswith("/") and href not in hrefs:
                    hrefs.append(href)
                collect(item.get("children") or [])

        collect(nav["nav_items"])
        self.assertTrue(hrefs)
        for href in hrefs:
            with self.subTest(href=href):
                self.assertEqual(self.client.get(href).status_code, 200)

    def test_header_renders_dropdown_markup(self):
        """The backend header renders the hover-dropdown affordance for pages with subpages."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"nav-dropdown", response.content)
        self.assertIn(b"@mouseenter=\"openSoon()\"", response.content)
        # About's children appear in the rendered dropdown panel.
        self.assertIn(b"/about/team/", response.content)
        self.assertIn(b"/about/founder/", response.content)
        self.assertIn(b"/about/startup/", response.content)

    def test_translation_model_is_unique_per_page_and_language(self):
        """Wagtail editors cannot accidentally create duplicate locale records."""
        from django.db import IntegrityError

        from apps.content.models.translations import PageTranslation

        page = AboutPage.objects.first()
        # Overlays are editor-managed now: the seed writes none, so the record
        # is created here to prove the (page, language) uniqueness contract.
        PageTranslation.objects.get_or_create(page=page, language="en")
        with self.assertRaises(IntegrityError):
            PageTranslation.objects.create(page=page, language="en")

    def test_fusion_render_mode_both_options(self):
        """Seeded content is served under both content-delivery options."""
        from django.conf import settings as django_settings

        # Option A — “data APIs” (default): the client renders from /apis/* JSON.
        self.assertFalse(django_settings.FUSION_RENDER_FIRST)
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Business events, built around", response.content)
        self.assertIn(b'name="fusion-render-mode" content="data-api"', response.content)

        # The same seeded content is available via JSON.
        data = self.client.get("/apis/pages/about/").json()
        self.assertEqual([s["label"] for s in data["stats"]], ["Open-source repos", "Blog posts", "Production sites", "Years building"])
        self.assertEqual([t["author"] for t in data["testimonials"]], ["Sarah Mitchell", "David Chen", "Amira Hassan"])

        # Option B — “fusion render first” still works via the header override.
        response = self.client.get("/", HTTP_X_FUSION_RENDER_FIRST="true")
        self.assertIn(b'name="fusion-render-mode" content="fusion-render"', response.content)

    def test_render_mode_api_reports_both_options(self):
        """/apis/render-mode/ reports the configured mode + per-request override."""
        # Default (data APIs).
        response = self.client.get("/apis/render-mode/")
        self.assertEqual(response.json()["fusion_render_first"], False)
        self.assertEqual(response.json()["mode"], "data-api")

        # Header override to render-first.
        response = self.client.get("/apis/render-mode/", HTTP_X_FUSION_RENDER_FIRST="true")
        self.assertEqual(response.json()["fusion_render_first"], True)
        self.assertEqual(response.json()["mode"], "fusion-render")

        # The django-fusion setting drives the mode, and the header overrides it.
        with self.settings(FUSION_RENDER_FIRST=True):
            response = self.client.get("/apis/render-mode/")
            self.assertEqual(response.json()["mode"], "fusion-render")
            response = self.client.get(
                "/apis/render-mode/", HTTP_X_FUSION_RENDER_FIRST="false"
            )
            self.assertEqual(response.json()["mode"], "data-api")
            # The page document is marked fusion-render too.
            response = self.client.get("/")
            self.assertIn(b'name="fusion-render-mode" content="fusion-render"', response.content)

    def test_contact_submit_endpoint(self):
        """POST /fragment/contact/ accepts JSON + HTMX and form-encoded bodies."""
        from apps.content.models.contact import ContactSubmission

        # JSON + HTMX (Astro ContactForm) → HTML fragment swapped into the form.
        response = self.client.post(
            "/fragment/contact/",
            data='{"name": "Test", "email": "t@example.com", "message": "A sufficiently long message."}',
            content_type="application/json",
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Thanks, Test", response.content)
        # The submission is persisted as a ContactSubmission snippet.
        submission = ContactSubmission.objects.get(form_id="landing-contact")
        self.assertEqual(submission.get_name(), "Test")
        self.assertEqual(submission.get_email(), "t@example.com")
        self.assertEqual(submission.submitted_data["message"], "A sufficiently long message.")
        self.assertEqual(submission.status, "Pending")

        # Form-encoded (Django template form) → JSON.
        response = self.client.post(
            "/fragment/contact/",
            data={"name": "Test", "email": "t@example.com", "message": "A sufficiently long message."},
        )
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"success": True, "message": "Thanks, Test! We'll be in touch."})
        self.assertEqual(ContactSubmission.objects.filter(form_id="landing-contact").count(), 2)

        # Invalid input → 400 and nothing persisted.
        before = ContactSubmission.objects.count()
        response = self.client.post(
            "/fragment/contact/",
            data='{"name": "", "email": "bad"}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContactSubmission.objects.count(), before)

    def test_seeded_buttons_navigate_to_real_pages(self):
        """Every seeded button/link href points at a real page — no dead /#cta
        anchors and no slash-less internal links (APPEND_SLASH is off, so
        "/contact" without a trailing slash would 404)."""
        # The site settings API serves the header CTA pointing at the page.
        settings = self.client.get("/apis/site/settings/").json()
        self.assertEqual(settings["nav_cta_url"], "/contact/")
        self.assertEqual(settings["nav_cta_label"], "Get Started")

        # No dead anchors anywhere on the rendered homepage.
        home = self.client.get("/").content.decode()
        self.assertNotIn("/#cta", home)
        self.assertNotIn('href="/contact"', home)
        self.assertNotIn('href="/about"', home)
        self.assertNotIn('href="/products"', home)
        self.assertNotIn('href="#"', home)
        # Real internal pages are linked with trailing slashes.
        self.assertIn('href="/contact/"', home)
        self.assertIn('href="/about/"', home)

        # The header/footer partials never fall back to /#cta either.
        for path in ("/about/", "/products/"):
            with self.subTest(path=path):
                content = self.client.get(path).content.decode()
                self.assertNotIn("/#cta", content)
                self.assertIn('href="/contact/"', content)

    def test_button_page_chooser_resolves_url_and_title(self):
        """A ButtonBlock whose editor picked a Wagtail page resolves to the
        live page URL — and the page title fills the button label — on both
        the data road (/apis/*) and the render road (Django fragments)."""
        home = HomePage.objects.first()
        target = ContactPage.objects.first()
        self.assertIsNotNone(target)

        home.hero = [
            {
                "type": "hero",
                "value": {
                    "badge": "",
                    "title": home.title,
                    "subtitle": "",
                    # Page chooser only — label + href left empty on purpose.
                    "primary_cta": {"label": "", "href": "", "page": target.pk, "style": "primary"},
                    # Manual external URL — must stay untouched.
                    "secondary_cta": {"label": "View on GitHub", "href": "https://github.com/mammhoud", "style": "secondary"},
                    "trusted_by": "",
                },
            }
        ]
        home.save_revision().publish()

        # Data road: the API resolves the chosen page to its URL + title label.
        data = self.client.get("/apis/pages/home/").json()
        primary = data["hero"]["primary_cta"]
        self.assertEqual(primary["href"], target.url)
        self.assertEqual(primary["label"], target.title)
        self.assertEqual(primary["page"]["url"], target.url)
        self.assertEqual(primary["page"]["title"], target.title)
        # Manual hrefs are preserved verbatim.
        self.assertEqual(data["hero"]["secondary_cta"]["href"], "https://github.com/mammhoud")
        self.assertEqual(data["hero"]["secondary_cta"]["label"], "View on GitHub")

        # Render road: the backend fragment renders the resolved link + title
        # (the anchor is multiline, so a whitespace-tolerant regex is used).
        import re

        fragment = self.client.get("/fragment/pages/home/").content.decode()
        self.assertIn(f'href="{target.url}"', fragment)
        self.assertRegex(
            fragment,
            rf'btn-primary">\s*{re.escape(target.title)}\s*</a>',
        )

    def test_htmx_fragment_serves_content_region_only(self):
        """HTMX requests get the fragment (content region), not the full document."""
        response = self.client.get("/about/", HTTP_HX_REQUEST="true")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["HX-Reswap"], "innerHTML")
        self.assertIn(b'id="page-content"', response.content)
        self.assertNotIn(b"<html", response.content)
        self.assertNotIn(b"site-header", response.content)

    def test_site_root_points_at_home(self):
        site = Site.objects.get(hostname="localhost")
        self.assertIsInstance(site.root_page.specific, HomePage)

    def test_landing_models_created(self):
        self.assertTrue(HomePage.objects.exists())
        for model in (
            AboutPage,
            ServicesPage,
            ProductsPage,
            FeaturesPage,
            BlogPage,
            PricingPage,
            ContactPage,
            FaqPage,
            PrivacyPage,
            ProductPage,
            TeamPage,
            FounderPage,
            StartupPage,
            BrandPage,
        ):
            self.assertTrue(model.objects.exists(), model.__name__)

    def test_page_tree(self):
        root = Page.objects.filter(depth=1).first()
        self.assertEqual({c.slug for c in root.get_children()}, {"home"})

        home = HomePage.objects.first()
        self.assertEqual(home.depth, 2)

        child_slugs = {c.slug for c in home.get_children()}
        self.assertEqual(
            child_slugs,
            {
                "about", "services", "products", "features", "blog", "brand",
                "pricing", "contact", "faq", "privacy", "shop",
                # Service detail documents + assistant + the webinar library —
                # root-level so both roads serve the Astro route URLs.
                # (/courses/ retired in W1: 301 to /webinars/, no page row.)
                "conferences", "webinars", "award-nights", "assistant",
            },
        )

        # Brand page carries the display-mode option (page / modal / both) and
        # is a real Wagtail model — the modal road reads it from the API.
        brand = BrandPage.objects.first()
        self.assertIsNotNone(brand)
        self.assertEqual(brand.display_mode, "both")
        brand_page = self.client.get("/brand/")
        self.assertEqual(brand_page.status_code, 200)
        for child in home.get_children():
            self.assertEqual(child.depth, 3, child.slug)

        # About subpages live one level deeper (/about/team/, /about/founder/,
        # /about/startup/).
        about = AboutPage.objects.first()
        team_slugs = {c.slug for c in about.get_children().live()}
        self.assertEqual(
            team_slugs, {"team", "founder", "startup"},
        )

    def test_company_redirects_to_about(self):
        """Company merged into About — /company/ permanently redirects and Company is not in the tree."""
        response = self.client.get("/company/")
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/about/")
        # No Company page in the nav or the tree.
        nav = self.client.get("/apis/navigation/").json()
        self.assertNotIn("Company", [item["label"] for item in nav["nav_items"]])

    def test_legacy_forge_pos_slug_redirects_to_the_awards_catalogue(self):
        """The old Forge POS slug redirects to the awards catalogue, not a retired product."""
        response = self.client.get("/products/forge-pos/")
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/products/")

    def test_unknown_product_slug_404s(self):
        """An unknown product slug is a 404 — never a silent fallback to another product."""
        response = self.client.get("/products/does-not-exist/")
        self.assertEqual(response.status_code, 404)

        # Known slugs still resolve (no regression from the 404 change).
        self.assertEqual(self.client.get("/products/signalroom/").status_code, 200)

    def test_preview_media_block_validates_kind_and_poster(self):
        """Preview media rejects mismatched extensions and invalid posters."""
        from django.core.exceptions import ValidationError

        from apps.content.blocks import EditionPreviewImageBlock

        block = EditionPreviewImageBlock()
        valid_image = block.clean({"url": "/static/related/operit/standard-checkout.jpg", "kind": "image", "poster": "", "label": "", "alt": ""})
        self.assertEqual(valid_image["kind"], "image")
        self.assertEqual(block.clean({"url": "/static/related/operit/standard-walkthrough.gif", "kind": "gif", "poster": "", "label": "", "alt": ""})["kind"], "gif")
        self.assertEqual(block.clean({"url": "/static/related/demo.webm", "kind": "video", "poster": "/static/related/poster.jpg", "label": "", "alt": ""})["kind"], "video")
        with self.assertRaises(ValidationError):
            block.clean({"url": "/static/related/demo.jpg", "kind": "video", "poster": "", "label": "", "alt": ""})
        with self.assertRaises(ValidationError):
            block.clean({"url": "/static/related/demo.jpg", "kind": "image", "poster": "/static/related/poster.jpg", "label": "", "alt": ""})

    def test_static_preview_asset_is_registered_by_django(self):
        """Django's staticfiles finder registers organized preview captures.

        The production proxy serves ``STATIC_ROOT`` directly; the HTTP route is
        smoke-tested against the running backend separately because Wagtail's
        test client can cache the catch-all resolver after page tests.
        """
        from django.contrib.staticfiles import finders

        # Assert against a capture the seed actually references, so this test
        # keeps verifying finder registration rather than a missing file.
        # (``standard-sale-complete.png`` was seeded but never committed, and has
        # been dropped from the seed data — see the preview-gallery tests.)
        path = finders.find("related/operit/standard-checkout.jpg")
        self.assertIsNotNone(path)
        path = str(path)
        self.assertTrue(path.endswith("/related/operit/standard-checkout.jpg"))
        self.assertGreater(__import__("os").path.getsize(path), 1000)

    def test_advanced_architecture_blog_post_is_seeded_without_code_blocks(self):
        """The advanced article is descriptive and keeps implementation detail off catalog pages."""
        post = BlogPostPage.objects.get(slug="advanced-content-architecture")
        self.assertEqual(post.category, "Architecture")
        self.assertEqual(post.read_time, "10 min read")
        self.assertIn("Model intent before appearance", str(post.body))
        self.assertIn("Design for safe change", str(post.body))
        self.assertFalse(post.snippets)

        response = self.client.get("/blog/advanced-content-architecture/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"When content becomes a product surface", response.content)
        self.assertIn(b"Model intent before appearance", response.content)
        self.assertIn(b"Design for safe change", response.content)
        self.assertNotIn(b"code sections", response.content.lower())

    def test_html_component_blog_sample_renders_code_preview_and_variants(self):
        """The seeded HTML sample keeps source visible and offers a sandboxed preview."""
        post = BlogPostPage.objects.get(slug="html-component-render-preview")
        self.assertIn("One document, two readings", str(post.body))
        self.assertEqual(len(post.variants), 2)
        self.assertEqual(post.variants[0].value["name"], "Rendered component")
        self.assertIn("/static/related/operit/standard-checkout.jpg", post.variants[0].value["screenshot_url"])

        snippet_section = post.snippets[0].value
        sample = snippet_section["snippets"][0]
        self.assertEqual(sample["language"], "html")
        self.assertTrue(sample["render_preview"])

        response = self.client.get("/blog/html-component-render-preview/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"A self-contained HTML component, rendered safely", response.content)
        self.assertIn(b"Render preview", response.content)
        self.assertIn(b'sandbox=""', response.content)
        self.assertIn(b"sandboxed HTML", response.content)
        self.assertIn(b"standard-checkout.jpg", response.content)

        data = self.client.get("/apis/pages/html-component-render-preview/").json()
        self.assertEqual(data["variants"][0]["name"], "Rendered component")
        # The API flattens each SnippetsSectionBlock to its item list (the
        # same flat contract the Astro road consumes), so the sample snippet
        # is data["snippets"][0] itself — not a nested section.
        self.assertEqual(data["snippets"][0]["render_preview"], True)

    def test_products_lists_product_pages(self):
        """/products/ lists the product pages (cards) alongside the project grid."""
        response = self.client.get("/products/")
        self.assertEqual(response.status_code, 200)
        for href in (
            b"/products/signalroom/",
            b"/products/runbook/",
            b"/products/seatmap/",
            b"/products/debrief/",
        ):
            self.assertIn(href, response.content)

        data = self.client.get("/apis/pages/products/").json()
        self.assertEqual(
            [p["slug"] for p in data["products"]],
            ["signalroom", "runbook", "seatmap", "debrief"],
        )

    def test_services_carries_offering_and_process(self):
        """Services renders the three service lines + the 'build as you go' process."""
        response = self.client.get("/services/")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"Three ways to put on the day",
            b"Conferences",
            b"Webinars",
            b"Award nights",
            b"How an event runs",
            b"Brief",
            b"Programme",
            b"Host",
            b"Publish",
        ):
            self.assertIn(marker, response.content)

    def test_products_carries_tools_catalogue(self):
        """Tools renders the four dummy-brand products and none of the retired ones."""
        response = self.client.get("/products/")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"Tools we run the room on",
            b"Signalroom",
            b"Runbook",
            b"Seatmap",
            b"Debrief",
        ):
            self.assertIn(marker, response.content)
        for marker in (
            b"Structa LMS",
            b"Structa CMS",
            b"django-bolt",
            b"/products/structa-lms/",
        ):
            self.assertNotIn(marker, response.content)

    def test_brand_page_renders_identity_boards(self):
        """The /brand/ page renders one identity board per live product with
        the brandkit story (essence, metaphor, construction, voice) and each
        product's own constructed mark (data-brand chip)."""
        response = self.client.get("/brand/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"One family, four marks", response.content)
        # Each tool carries its own brandkit story and a constructed mark.
        for marker in (
            b"The room, answered.",
            b"The running order, held.",
            b"Every guest, placed.",
            b"What the room said, on the record.",
        ):
            self.assertIn(marker, response.content)
        for data_brand in (
            b"data-brand=\"signalroom\"",
            b"data-brand=\"runbook\"",
            b"data-brand=\"seatmap\"",
            b"data-brand=\"debrief\"",
        ):
            self.assertIn(data_brand, response.content)
        data = self.client.get("/apis/brand/").json()
        self.assertEqual(
            [board["slug"] for board in data["boards"]],
            ["signalroom", "runbook", "seatmap", "debrief"],
        )

    def test_product_logo_styles_assigned(self):
        """Each seeded product carries its own constructed logo style — the
        family system, not shared generic marks."""
        expected = {
            "signalroom": "spark",
            "runbook": "ascent",
            "seatmap": "isometric",
            "debrief": "research",
        }
        for slug, style in expected.items():
            with self.subTest(slug=slug):
                page = ProductPage.objects.filter(slug=slug).first()
                self.assertIsNotNone(page, slug)
                self.assertEqual(page.logo_style, style)

    def test_brand_in_footer_not_nav(self):
        """Brand moved to footer-only — reachable from the footer, never the header nav."""
        nav = self.client.get("/apis/navigation/").json()
        nav_labels = [item["label"] for item in nav["nav_items"]]
        self.assertNotIn("Brand", nav_labels)

        # The footer still links to /brand/ on every page.
        for path in ("/", "/about/", "/products/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertIn(b'href="/brand/"', response.content)
                self.assertIn(b'data-footer-newsletter', response.content)
                self.assertIn(b'id="footer-newsletter-email"', response.content)

    def test_allauth_server_pages_render(self):
        """Full allauth pages render at /accounts/* with the branded layout."""
        from django.contrib.auth import get_user_model

        # Entrance pages are public.
        pages = (
            "/accounts/login/",
            "/accounts/signup/",
            "/accounts/password/reset/",
        )
        for path in pages:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200, path)
                self.assertIn(b"Custom Platforms", response.content)
                self.assertIn(b"auth-card", response.content)

        # Manage pages require an authenticated session (302 → login).
        User = get_user_model()
        user = User.objects.create_user("manage@custom-platform.com", "manage@custom-platform.com", "pass-1234")
        self.client.force_login(user)
        for path in (
            "/accounts/password/change/",
            "/accounts/email/",
            "/accounts/logout/",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200, path)
                self.assertIn(b"auth-card", response.content)

        # Default (non-overridden) allauth templates — e.g. reauthenticate — keep
        # the branded card shell too, via the auth_inner/content dual bridge.
        response = self.client.get("/accounts/reauthenticate/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"auth-card", response.content)
        self.assertIn(b"back to custom-platform", response.content)

    def test_allauth_email_confirmation_flow(self):
        """Signup renders the confirmation page + branded email templates render."""
        from types import SimpleNamespace

        from allauth.account.models import EmailAddress
        from django.contrib.auth import get_user_model
        from django.core import mail
        from django.template.loader import render_to_string

        User = get_user_model()
        user = User.objects.create_user("confirm@custom-platform.com", "confirm@custom-platform.com", "pass-1234")
        site = SimpleNamespace(name="Custom Platforms", domain="custom-platform")

        email_ctx = {
            "activate_url": "http://testserver/confirm/abc",
            "user": user,
            "current_site": site,
            "key": "abc",
        }

        # The email templates (branded HTML + subject) render for confirmation.
        subject = render_to_string("account/email/email_confirmation_subject.txt")
        self.assertIn("Custom Platforms", subject)
        body = render_to_string("account/email/email_confirmation_message.html", email_ctx)
        self.assertIn("Confirm email address", body)
        self.assertIn("http://testserver/confirm/abc", body)

        # Password reset email template renders the branded CTA.
        reset = render_to_string(
            "account/email/password_reset_key_message.html",
            {"password_reset_url": "http://testserver/reset/xyz", "user": user, "current_site": site},
        )
        self.assertIn("Reset password", reset)
        self.assertIn("http://testserver/reset/xyz", reset)

        # A real password reset request sends a branded email (console backend → outbox).
        # Mandatory verification: the reset flow needs a confirmed address on record.
        reset_user = User.objects.create_user("reset@custom-platform.com", "reset@custom-platform.com", "pass-1234")
        EmailAddress.objects.create(
            user=reset_user, email="reset@custom-platform.com", verified=True, primary=True
        )
        response = self.client.post(
            "/accounts/password/reset/",
            {"email": "reset@custom-platform.com"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(mail.outbox)
        self.assertIn("Custom Platforms", mail.outbox[0].subject)

    def test_newsletter_subscribe_persists(self):
        """POST /api/newsletter/subscribe/ persists a NewsletterSubscriber row."""
        from apps.content.models.newsletter import NewsletterSubscriber

        # HTMX request → HTML fragment.
        response = self.client.post(
            "/api/newsletter/subscribe/",
            data={"email": "news@custom-platform.com", "source": "footer"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Subscribed", response.content)
        self.assertTrue(NewsletterSubscriber.objects.filter(email="news@custom-platform.com").exists())

        # JSON request → JSON success; duplicate email upserts (no new row).
        response = self.client.post(
            "/api/newsletter/subscribe/",
            data='{"email": "news@custom-platform.com", "source": "contact"}',
            content_type="application/json",
        )
        self.assertJSONEqual(response.content, {"success": True, "message": "Subscribed! We'll send updates to news@custom-platform.com."})
        self.assertEqual(NewsletterSubscriber.objects.filter(email="news@custom-platform.com").count(), 1)
        sub = NewsletterSubscriber.objects.get(email="news@custom-platform.com")
        self.assertTrue(sub.is_active)

        # Invalid email → 400, nothing persisted.
        response = self.client.post(
            "/api/newsletter/subscribe/",
            data={"email": "not-an-email"},
        )
        self.assertEqual(response.status_code, 400)

        # Status endpoint reports the active count.
        status = self.client.get("/api/newsletter/status/")
        self.assertEqual(status.json()["subscriber_count"], 1)

    def test_brand_api_and_modal_triggers(self):
        """/apis/brand/ serves the boards (page + modal share one source) and
        product pages carry the [data-open-brand] modal triggers + the modal
        markup (fusion:open-brand listener, marks map)."""
        data = self.client.get("/apis/brand/").json()
        boards = data.get("boards", [])
        self.assertEqual(
            [board["slug"] for board in boards],
            ["signalroom", "runbook", "seatmap", "debrief"],
        )
        signalroom = boards[0]
        self.assertEqual(signalroom["name"], "Signalroom")
        self.assertEqual(signalroom["mark"], "spark")
        self.assertEqual(signalroom["brand"], "signalroom")
        self.assertTrue(signalroom["swatches"])
        self.assertIn("essence", signalroom)
        self.assertIn("metaphor", signalroom)

        # display_mode is exposed on the page API (BrandPage is a real model).
        page_data = self.client.get("/apis/pages/brand/").json()
        self.assertEqual(page_data.get("display_mode"), "both")

        # The tool page and the catalogue render the shared brand modal.
        response = self.client.get("/products/signalroom/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"fusion:open-brand", response.content)
        self.assertIn(b"/apis/brand/", response.content)

        listing = self.client.get("/products/")
        self.assertEqual(listing.status_code, 200)
        self.assertIn(b"Signalroom", listing.content)

    def test_display_mode_mixin_applied_to_product_and_team_pages(self):
        """DisplayModeMixin (page / modal / both) covers ProductPage + TeamPage
        with the same field, admin panel and API exposure as BrandPage."""
        from apps.pages.models import ProductPage, TeamPage

        # Field present with the shared default on every page type.
        for model in (ProductPage, TeamPage):
            self.assertIn("display_mode", [f.name for f in model._meta.fields])
        self.assertEqual(ProductPage.objects.first().display_mode, "both")
        self.assertEqual(TeamPage.objects.first().display_mode, "both")

        # Admin panel present (the same display_panels the BrandPage uses).
        for model in (ProductPage, TeamPage):
            panel_fields = [getattr(p, "field_name", None) for p in model.content_panels]
            self.assertIn("display_mode", panel_fields)

        # Page API exposes it for both page types (same hasattr road as Brand).
        for slug in ("signalroom", "team"):
            page_data = self.client.get(f"/apis/pages/{slug}/").json()
            self.assertEqual(page_data.get("display_mode"), "both")

    def test_display_mode_flows_to_product_and_pricing_apis(self):
        """Product cards + pricing tabs carry display_mode, so the frontend
        can surface modal-only products consistently across every API road."""
        # Product cards (the /products/ listing payload on the page API).
        listing = self.client.get("/apis/pages/products/").json()
        cards = listing.get("products", [])
        self.assertTrue(cards)
        self.assertTrue(all(card.get("display_mode") == "both" for card in cards))

        # Pricing tabs (PricingPage.get_product_pricing → /apis/pricing/).
        pricing_data = self.client.get("/apis/pricing/").json()
        products = pricing_data.get("products", [])
        self.assertTrue(products)
        self.assertTrue(all(p.get("display_mode") == "both" for p in products))

        # The dedicated pricing page HTML renders from the same payload.
        pricing_page = self.client.get("/pricing/")
        self.assertEqual(pricing_page.status_code, 200)
        # Editing the flag propagates to the live API roads.
        product = ProductPage.objects.first()
        product.display_mode = "page"
        product.save()
        try:
            fresh = self.client.get("/apis/pages/products/").json()["products"]
            self.assertEqual(next(c for c in fresh if c["slug"] == product.slug)["display_mode"], "page")
            fresh_pricing = self.client.get("/apis/pricing/").json()["products"]
            self.assertEqual(next(p for p in fresh_pricing if p["slug"] == product.slug)["display_mode"], "page")
        finally:
            product.display_mode = "both"
            product.save()

    def test_blog_renders_post_grid(self):
        """Blog renders the seeded post grid (hero + cards + cta)."""
        response = self.client.get("/blog/")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"Ideas for the next release",
            b"A fast first visit is a product decision",
            b"Designing bilingual journeys without duplication",
            b"monorepo-six-products",
            b"The best rooms are the ones people come back to",
        ):
            self.assertIn(marker, response.content)

    def test_blog_post_pages_render_with_body(self):
        """Each seeded BlogPostPage renders at /blog/<slug>/ with its body content."""
        for slug, body_marker in (
            ("why-landing-pages-as-documents", b"The document model"),
            ("htmx-fragments-vs-json-apis", b"The API contract tax"),
            ("wagtail-streamfield-marketing", b"Sections, not pages"),
            ("alpine-reactivity-landing", b"A few x-data attributes"),
            ("monorepo-six-products", b"Shared everything"),
            ("server-time-streamed-htmx", b"/fragment/ping/"),
        ):
            with self.subTest(slug=slug):
                response = self.client.get(f"/blog/{slug}/")
                self.assertEqual(response.status_code, 200, slug)
                self.assertIn(body_marker, response.content)
                self.assertIn(b"All posts", response.content)

    def test_unknown_blog_slug_404s(self):
        """An unknown blog post slug is a 404 — never a silent fallback."""
        response = self.client.get("/blog/does-not-exist/")
        self.assertEqual(response.status_code, 404)

        # Known slugs still resolve (no regression from the 404 change).
        self.assertEqual(
            self.client.get("/blog/why-landing-pages-as-documents/").status_code, 200
        )

    def test_blog_post_children_created(self):
        """BlogPostPage children exist under the Blog index with matching slugs."""
        blog = BlogPage.objects.first()
        child_slugs = {c.slug for c in blog.get_children().live()}
        self.assertEqual(
            child_slugs,
            {
                "why-landing-pages-as-documents",
                "htmx-fragments-vs-json-apis",
                "wagtail-streamfield-marketing",
                "alpine-reactivity-landing",
                "monorepo-six-products",
                "server-time-streamed-htmx",
                "advanced-content-architecture",
                "html-component-render-preview",
                "formint-pos-data-model",
                "structa-lms-content-model",
                "operit-block-library",
            },
        )
        self.assertTrue(BlogPostPage.objects.exists())

    def test_deep_dive_posts_render_code_variants_and_comments(self):
        """The code moved off product pages renders on the deep-dive posts,
        with screenshot variants + a logged-in-only comment section."""
        response = self.client.get("/blog/formint-pos-data-model/")
        self.assertEqual(response.status_code, 200)
        # The moved code section (SnippetsSectionBlock on BlogPostPage).
        self.assertIn(b"SQLite schema (Diesel up.sql)", response.content)
        self.assertIn(b"Tauri command (invoice PDF)", response.content)
        # Screenshot variants with hyperlinks.
        self.assertIn(b"post-variant__frame", response.content)
        # Anonymous visitors see the sign-in prompt, never the form.
        self.assertIn(b"Sign in to join the conversation", response.content)
        self.assertNotIn(b"hx-post=\"/apis/blog/", response.content)

    def test_code_sections_are_owned_only_by_blog_posts(self):
        """Product pages have no seeded or public code sections.

        Engineering deep dives remain the single destination for source code;
        product pages retain the visual-preview contract even if old revisions
        once contained legacy snippets.
        """
        from django.core.exceptions import ValidationError

        from apps.pages.models import BlogPostPage, ProductPage

        for slug in ("signalroom", "seatmap", "debrief"):
            with self.subTest(slug=slug):
                product = ProductPage.objects.get(slug=slug)
                self.assertFalse(product.snippets)
                with self.assertRaises(ValidationError):
                    product.snippets = [("snippets", {"title": "Legacy", "snippets": []})]
                    product.full_clean()
                product.snippets = []
                response = self.client.get(f"/products/{slug}/")
                self.assertEqual(response.status_code, 200, slug)
                self.assertNotIn(b"Models &amp; snippets", response.content)
                self.assertNotIn(b'id="snippets"', response.content)
                self.assertNotIn("snippets", self.client.get(f"/apis/pages/{slug}/").json())

        for slug in (
            "formint-pos-data-model",
            "structa-lms-content-model",
            "operit-block-library",
        ):
            with self.subTest(slug=slug):
                post = BlogPostPage.objects.get(slug=slug)
                self.assertTrue(post.snippets)
                self.assertIn(b"code sections", self.client.get(f"/blog/{slug}/").content.lower())

    def test_blog_comments_api_requires_login_and_serves_approved(self):
        """Comments: public GET of approved only, POST gated on auth, and the
        moderation flag hides comments from every road."""
        from django.contrib.auth import get_user_model

        from apps.content.models.comments import PostComment

        post = BlogPostPage.objects.get(slug="why-landing-pages-as-documents")
        user = get_user_model().objects.create_user(
            "commenter@custom-platform.com", "commenter@custom-platform.com", "pass-1234"
        )
        approved = PostComment.objects.create(
            post=post, author=user, body="A genuinely useful comment.", is_approved=True
        )
        PostComment.objects.create(
            post=post, author=user, body="Hidden by moderation.", is_approved=False
        )

        # Public GET serves only approved comments.
        data = self.client.get(f"/apis/blog/{post.slug}/comments/").json()
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["comments"][0]["body"], "A genuinely useful comment.")

        # Anonymous POST is rejected with 401.
        anon = self.client.post(
            f"/apis/blog/{post.slug}/comments/", {"body": "no auth"}
        )
        self.assertEqual(anon.status_code, 401)

        # Authenticated POST creates + returns the comment.
        self.client.force_login(user)
        created = self.client.post(
            f"/apis/blog/{post.slug}/comments/",
            data='{"body": "Signed in, so this works."}',
            content_type="application/json",
        )
        self.assertEqual(created.status_code, 201)
        payload = created.json()
        self.assertEqual(payload["display"], "commenter")
        self.assertEqual(payload["body"], "Signed in, so this works.")
        self.assertTrue(
            PostComment.objects.filter(post=post, body="Signed in, so this works.").exists()
        )

        # The logged-in render road shows the form; moderation hides comments.
        page = self.client.get(f"/blog/{post.slug}/")
        self.assertIn(b"hx-post=\"/apis/blog/", page.content)
        self.assertIn(b"A genuinely useful comment.", page.content)
        self.assertNotIn(b"Hidden by moderation.", page.content)
        self.assertEqual(PostComment.objects.filter(post=post, is_approved=True).count(), 2)

    def test_blog_post_hero_and_variants_serialized(self):
        """The page API exposes hero_screenshot_url + variants (with links)."""
        post = BlogPostPage.objects.get(slug="formint-pos-data-model")
        post.hero_screenshot_url = "https://example.com/formints.png"
        post.save(update_fields=["hero_screenshot_url"])
        try:
            data = self.client.get("/apis/pages/formint-pos-data-model/").json()
            self.assertEqual(
                data.get("hero_screenshot_url"), "https://example.com/formints.png"
            )
            variants = data.get("variants", [])
            self.assertEqual(len(variants), 2)
            self.assertEqual(variants[0]["name"], "Community terminal")
            self.assertEqual(
                variants[0]["link_href"], "/products/formint-pos/preview/community/"
            )
            self.assertIn("snippets", data)
        finally:
            post.hero_screenshot_url = ""
            post.save(update_fields=["hero_screenshot_url"])

    def test_pricing_renders_product_tabs_and_faq(self):
        """Pricing renders the tabbed per-product editions and links out to the FAQ."""
        response = self.client.get("/pricing/")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"What a seat, a table and a season cost",
            b"Signalroom",
            b"Runbook",
            b"Seatmap",
            b"Debrief",
            b"Read the FAQ",
        ):
            self.assertIn(marker, response.content)
        # The generic FAQ moved to /faq/ — pricing just links to it.
        self.assertNotIn(b"Frequently asked questions", response.content)
        # No legacy generic tiers; hidden products get no tab and no link.
        self.assertNotIn(b"Starter", response.content)
        self.assertNotIn(b"/products/structa-lms/", response.content)
        # The API drives the tabs.
        data = self.client.get("/apis/pricing/").json()
        slugs = [p["slug"] for p in data["products"]]
        self.assertEqual(slugs, ["signalroom", "runbook", "seatmap", "debrief"], slugs)

    def test_faq_and_privacy_not_in_nav(self):
        """FAQ + Privacy are footer-only — never in the header nav (HTML or API)."""
        response = self.client.get("/")
        content = response.content.decode()
        nav_region = content[content.index('aria-label="Main"'):]
        nav_region = nav_region[: nav_region.index("</nav>")]
        self.assertNotIn("/faq/", nav_region)
        self.assertNotIn("/privacy/", nav_region)
        # New pages ARE in the nav.
        self.assertIn("/blog/", nav_region)
        self.assertIn("/pricing/", nav_region)

        data = self.client.get("/apis/navigation/").json()
        nav_labels = [item["label"] for item in data["nav_items"]]
        self.assertNotIn("FAQ", nav_labels)
        self.assertNotIn("Privacy Policy", nav_labels)
        self.assertIn("Blog", nav_labels)
        self.assertIn("Pricing", nav_labels)



    def test_service_detail_pages_render_from_seed(self):
        """Service detail routes serve seeded hero + cards + checklist + CTA.

        The Astro service pages (/conferences/, /webinars/, /award-nights/)
        render from /apis/pages/<slug>/ — no hardcoded page copy may remain
        in the frontend, so the API must carry every section.
        """
        for slug, hero_title, card_title, checklist_line in (
            (
                "conferences",
                "A single-track day worth the travel.",
                "The programme",
                "One question, one track.",
            ),
            (
                "webinars",
                "The webinar library",
                "The format",
                "One hour, recorded, worth the time.",
            ),
            (
                "award-nights",
                "The night the season ends on.",
                "Categories and judging",
                "Judged before the room fills.",
            ),
        ):
            with self.subTest(slug=slug):
                response = self.client.get(f"/{slug}/")
                self.assertEqual(response.status_code, 200, slug)
                self.assertContains(response, hero_title)
                data = self.client.get(f"/apis/pages/{slug}/").json()
                self.assertEqual(data["hero"]["title"], hero_title)
                cards = data["features"]
                self.assertGreaterEqual(len(cards), 3)
                self.assertIn(card_title, [card["title"] for card in cards])
                if checklist_line is None:
                    self.assertFalse(data.get("body"))
                else:
                    self.assertIn(checklist_line, data.get("body", ""))
                self.assertTrue(data["cta"]["title"])
                heads = {
                    section["field"]: section
                    for section in data.get("sections", [])
                }
                self.assertIn("features", heads)
                # Service detail pages stay out of menus and the nav payload.
                page = FeaturesPage.objects.get(slug=slug)
                self.assertFalse(page.show_in_menus)
        nav_hrefs = [
            item.get("href", "")
            for item in self.client.get("/apis/navigation/").json().get("nav_items", [])
        ]
        # Webinars is the library and a header destination (W1); the rest stay
        # out of the menus.
        self.assertIn("/webinars/", nav_hrefs)
        for slug in ("conferences", "award-nights", "assistant"):
            self.assertNotIn(f"/{slug}/", nav_hrefs)

    def test_assistant_and_webinars_landing_pages(self):
        """Assistant + webinar library Astro routes render backend-owned hero/CTA."""
        for slug, hero_title in (
            ("assistant", "Custom Platforms Assistant"),
            ("webinars", "The webinar library"),
        ):
            with self.subTest(slug=slug):
                response = self.client.get(f"/{slug}/")
                self.assertEqual(response.status_code, 200, slug)
                self.assertContains(response, hero_title)
                data = self.client.get(f"/apis/pages/{slug}/").json()
                self.assertEqual(data["hero"]["title"], hero_title)
        library_cta = self.client.get("/apis/pages/webinars/").json()["cta"]
        self.assertIn("Bring a webinar", library_cta["title"])

    def test_home_outcomes_and_reading_are_backend_owned(self):
        """Home conversion layer + related reading come from /apis/pages/home/."""
        data = self.client.get("/apis/pages/home/").json()
        (framework,) = data["outcomes"]
        self.assertEqual(
            framework["heading"], "Give your team more room to do its best work."
        )
        self.assertEqual(len(framework["metrics"]), 4)
        self.assertEqual(len(framework["problems"]), 4)
        self.assertEqual(len(framework["outcomes"]), 3)
        self.assertEqual(
            framework["outcomes"][0]["title"], "More time for meaningful work"
        )
        self.assertEqual(
            framework["steps"], ["Discover", "Design", "Automate", "Scale", "Optimize"]
        )
        self.assertEqual(len(framework["faqs"]), 4)
        self.assertIn("friction", framework["band_title"])
        posts = data["blog"]
        self.assertEqual(len(posts), 2)
        self.assertEqual(posts[0]["slug"], "why-landing-pages-as-documents")
        heads = {section["field"]: section for section in data.get("sections", [])}
        self.assertEqual(heads["blog"]["title"], "Go deeper before you decide")
        # Django road renders the same framework from the same blocks.
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Give your team more room to do its best work.")
        self.assertContains(response, "More time for meaningful work")

    def test_services_event_standard_is_backend_owned(self):
        """The every-event standard grid on /services/ comes from ServicesPage.features."""
        data = self.client.get("/apis/pages/services/").json()
        features = data["features"]
        self.assertEqual(len(features), 5)
        titles = [feature["title"] for feature in features]
        self.assertIn("Programme and run sheet", titles)
        self.assertIn("Awards in-house", titles)
        heads = {section["field"]: section for section in data.get("sections", [])}
        self.assertIn("every event", heads["features"]["title"])
    def test_tool_products_render_editions_and_pricing(self):
        """Every tool renders its plans and prices through the page API."""
        expected = {
            "signalroom": ["Room", "Hall", "Festival"],
            "runbook": ["Solo", "Studio", "Agency"],
            "seatmap": ["Table", "Ballroom", "Venue"],
            "debrief": ["Single event", "Season", "Programme"],
        }
        for slug, names in expected.items():
            with self.subTest(slug=slug):
                response = self.client.get(f"/products/{slug}/")
                self.assertEqual(response.status_code, 200, slug)
                for name in names:
                    self.assertIn(name.encode(), response.content)
                data = self.client.get(f"/apis/pages/{slug}/").json()
                self.assertEqual([e["name"] for e in data["editions"]], names)
                self.assertTrue(all(e["price"] for e in data["editions"]))
                self.assertTrue(data["editions"][0]["preview_href"])

    def test_tool_product_api_has_no_code_sections(self):
        """Code stays on blog deep dives; tool pages carry no snippets."""
        for slug in ("signalroom", "seatmap", "debrief"):
            with self.subTest(slug=slug):
                data = self.client.get(f"/apis/pages/{slug}/").json()
                self.assertNotIn("snippets", data)
                self.assertEqual(data.get("preview_gallery"), [])

    def test_tool_editions_point_at_the_order_conversation(self):
        """Tool edition CTAs lead to the contact form, not a vendor checkout."""
        for slug in ("signalroom", "runbook", "seatmap", "debrief"):
            with self.subTest(slug=slug):
                data = self.client.get(f"/apis/pages/{slug}/").json()
                self.assertEqual(
                    {edition["cta_href"] for edition in data["editions"]}, {"/contact/"}
                )

    def test_tool_catalog_flags_are_repaired_by_reseed(self):
        """A seed rerun restores the tools' listing flags in this catalog tree."""
        product = ProductPage.objects.get(slug="signalroom")
        product.show_on_home = False
        product.hidden = True
        product.save(update_fields=["show_on_home", "hidden"])

        SeedCommand().handle()

        product.refresh_from_db()
        self.assertTrue(product.show_on_home)
        self.assertFalse(product.hidden)

    def test_legacy_product_snippets_are_cleared_by_reseed(self):
        """Stale snippet data on a tool row is cleared and its FAQ kept."""
        product = ProductPage.objects.get(slug="signalroom")
        product.snippets = [("snippets", {"title": "Legacy", "snippets": []})]
        product.save(clean=False)

        SeedCommand().handle()

        refreshed = ProductPage.objects.get(slug="signalroom")
        self.assertFalse(refreshed.snippets)
        self.assertTrue(refreshed.faq)


class NewsletterEmailAndSyncTestCase(TestCase):
    """Welcome email, provider sync, and the Wagtail broadcast action.

    Uses the real console→locmem mail backend (``mail.outbox``), so a fresh
    subscription through the API is asserted end-to-end. No page seeding is
    needed — subscribers are created directly.
    """

    def setUp(self):
        # Each case posts a few signups; the per-IP throttle must not carry
        # counters over from a previous test.
        cache.clear()

    def test_scheduled_newsletter_task_is_registered_for_the_scheduler(self):
        """The 5-minute sweep is a real @task(schedule=...) registry entry.

        The APScheduler bridge only registers entries carrying a ``schedule`;
        this is the guard that keeps REUSE/SCHEDULED/IMMEDIATE campaigns
        actually firing when ``python -m django_fusion.tasks.scheduler`` (or
        the worker process) runs.
        """
        from plugins.workers.email_tasks import send_scheduled_newsletters

        scheduled = {entry.name: entry for entry in task_registry.scheduled_tasks()}
        entry = scheduled.get("plugins.workers.email_tasks.send_scheduled_newsletters")
        self.assertIsNotNone(
            entry,
            "send_scheduled_newsletters must be a @task(schedule=...) registry entry",
        )
        self.assertEqual(entry.schedule, "*/5 * * * *")
        # Sanity: the task body runs the same pipeline as the command.
        self.assertIsNotNone(send_scheduled_newsletters)

    def _subscribe(self, email, source="footer", **extra):
        return self.client.post(
            "/api/newsletter/subscribe/",
            {"email": email, "source": source},
            **extra,
        )

    def test_welcome_email_sent_on_fresh_subscribe(self):
        """A fresh signup gets the branded welcome email + a welcome_sent_at stamp."""
        from django.core import mail

        from apps.content.models.newsletter import NewsletterSubscriber

        response = self._subscribe("welcome@custom-platform.com")
        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ["welcome@custom-platform.com"])
        self.assertIn("Welcome to Custom Platforms", message.subject)
        # HTML part is the branded shell; plain part rides along.
        html = message.alternatives[0][0]
        self.assertIn("You're on the list", html)
        self.assertIn("Signalroom", html)
        self.assertIn("conferences, the webinars and the award nights", html)
        self.assertIn("Browse the tools", html)

        subscriber = NewsletterSubscriber.objects.get(email="welcome@custom-platform.com")
        self.assertIsNotNone(subscriber.welcome_sent_at)
        # No provider configured in tests → no sync stamp.
        self.assertIsNone(subscriber.provider_synced_at)

    def test_no_welcome_email_on_resubscribe(self):
        """Re-subscribing (upsert) does not re-send the welcome email."""
        from django.core import mail

        self._subscribe("again@custom-platform.com")
        self._subscribe("again@custom-platform.com", source="contact")
        self.assertEqual(len(mail.outbox), 1)

    def test_broadcast_sends_to_active_subscribers_only(self):
        """The broadcast service emails active subscribers, not paused ones."""
        from django.core import mail

        from apps.content.models.newsletter import NewsletterSubscriber
        from apps.content.services.newsletter import send_newsletter_broadcast

        for index, active in enumerate([True, True, False]):
            NewsletterSubscriber.objects.create(email=f"b{index}@custom-platform.com", is_active=active)

        sent = send_newsletter_broadcast("Product update", "Here is the news.")
        self.assertEqual(sent, 2)
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual({m.to[0] for m in mail.outbox}, {"b0@custom-platform.com", "b1@custom-platform.com"})
        html = mail.outbox[0].alternatives[0][0]
        self.assertIn("Here is the news.", html)

        # include_inactive widens to the whole list (including paused).
        sent = send_newsletter_broadcast("All", "Everyone.", include_inactive=True)
        self.assertEqual(sent, 3)

    def test_broadcast_admin_view_requires_staff(self):
        """The broadcast page redirects anonymous users to the Wagtail admin login."""
        from django.contrib.auth import get_user_model

        response = self.client.get("/admin/newsletter/broadcast/")
        self.assertEqual(response.status_code, 302)

        staff = get_user_model().objects.create_user(
            "staff@custom-platform.com", "staff@custom-platform.com", "pass-1234", is_staff=True,
        )
        self.client.force_login(staff)
        response = self.client.get("/admin/newsletter/broadcast/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Email subscribers")
        self.assertContains(response, "active subscriber")

    def test_broadcast_admin_view_sends(self):
        """A staff POST through the Wagtail action emails every active subscriber."""
        from django.contrib.auth import get_user_model
        from django.core import mail

        from apps.content.models.newsletter import NewsletterSubscriber

        NewsletterSubscriber.objects.create(email="target@custom-platform.com")
        staff = get_user_model().objects.create_user(
            "staff2@custom-platform.com", "staff2@custom-platform.com", "pass-1234", is_staff=True,
        )
        self.client.force_login(staff)

        response = self.client.post(
            "/admin/newsletter/broadcast/",
            {"subject": "Product update", "message": "Here is the news."},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["target@custom-platform.com"])
        self.assertIn("Here is the news.", mail.outbox[0].alternatives[0][0])

    def test_snippet_admin_lists_subscribers_with_broadcast_button(self):
        """The snippet index renders the subscriber list + the broadcast header button."""
        from django.contrib.auth import get_user_model
        from django.contrib.auth.models import Permission
        from django.urls import reverse

        from apps.content.models.newsletter import NewsletterSubscriber

        NewsletterSubscriber.objects.create(email="listed@custom-platform.com")
        staff = get_user_model().objects.create_user(
            "staff3@custom-platform.com", "staff3@custom-platform.com", "pass-1234", is_staff=True,
        )
        # Programmatic staff users need admin access + the model's change
        # permission to reach the snippet list.
        staff.user_permissions.add(Permission.objects.get(codename="access_admin"))
        change_perm = Permission.objects.get(
            content_type__app_label="content", codename="change_newslettersubscriber",
        )
        staff.user_permissions.add(change_perm)
        self.client.force_login(staff)

        url = reverse("wagtailsnippets_content_newslettersubscriber:list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "listed@custom-platform.com")
        self.assertContains(response, "Email subscribers")
        self.assertContains(response, "/admin/newsletter/broadcast/")

    def test_mailchimp_sync_on_subscribe(self):
        """With a provider configured, subscribing pushes the row to Mailchimp."""
        from unittest.mock import patch

        from apps.content.models.newsletter import NewsletterSubscriber

        with patch("urllib.request.urlopen") as mock_open:
            mock_open.return_value.__enter__.return_value.read.return_value = b"{}"
            with self.settings(
                NEWSLETTER_PROVIDER="mailchimp",
                NEWSLETTER_MAILCHIMP_API_KEY="test-api-key",
                NEWSLETTER_MAILCHIMP_LIST_ID="list-1",
            ):
                response = self._subscribe("mc@custom-platform.com")

        self.assertEqual(response.status_code, 200)
        mock_open.assert_called_once()
        request = mock_open.call_args.args[0]
        self.assertIn("api.mailchimp.com/3.0/lists/list-1/members/", request.full_url)
        # Mailchimp authenticates with HTTP Basic where the username IS the key.
        import base64
        auth = request.headers["Authorization"]
        self.assertTrue(auth.startswith("Basic "))
        self.assertIn("test-api-key", base64.b64decode(auth.split(" ", 1)[1]).decode())

        subscriber = NewsletterSubscriber.objects.get(email="mc@custom-platform.com")
        self.assertIsNotNone(subscriber.provider_synced_at)

    def test_provider_sync_skipped_when_unconfigured(self):
        """Without a provider, subscribing is a no-op for sync (no network)."""
        from apps.content.models.newsletter import NewsletterSubscriber

        self._subscribe("nosync@custom-platform.com")
        subscriber = NewsletterSubscriber.objects.get(email="nosync@custom-platform.com")
        self.assertIsNone(subscriber.provider_synced_at)

    def test_sync_management_command_reports_when_unconfigured(self):
        """The bulk export command explains when no provider is configured."""
        from io import StringIO

        from django.core.management import call_command

        out = StringIO()
        call_command("sync_newsletter_provider", stdout=out, stderr=out)
        self.assertIn("No NEWSLETTER_PROVIDER configured", out.getvalue())


class NewsletterCampaignTestCase(TestCase):
    """Campaign authoring → preview → send now / schedule / reuse schedule."""

    @classmethod
    def setUpTestData(cls):
        from apps.content.models.newsletter import NewsletterSubscriber

        cls.active_a = NewsletterSubscriber.objects.create(email="a@custom-platform.com")
        cls.active_b = NewsletterSubscriber.objects.create(email="b@custom-platform.com")
        cls.paused = NewsletterSubscriber.objects.create(
            email="paused@custom-platform.com", is_active=False
        )

    def _campaign(self, **kwargs):
        from apps.content.models.newsletter import NewsletterCampaign

        defaults = {
            "title": "Ship notes",
            "schedule_type": NewsletterCampaign.IMMEDIATE,
            "audience_type": NewsletterCampaign.ACTIVE,
            "body": [("heading", "This month"), ("paragraph", "<p>Shipped things.</p>")],
        }
        defaults.update(kwargs)
        return NewsletterCampaign.objects.create(**defaults)

    def test_send_now_delivers_to_active_subscribers_only(self):
        from django.core import mail

        from apps.content.services.newsletter import send_campaign

        campaign = self._campaign()
        sent = send_campaign(campaign, force_now=True)
        self.assertEqual(sent, 2)
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual({m.to[0] for m in mail.outbox}, {"a@custom-platform.com", "b@custom-platform.com"})
        campaign.refresh_from_db()
        self.assertIsNotNone(campaign.sent_date)
        self.assertEqual(campaign.total_recipients, 2)
        # Subject pattern from the seeded default template.
        self.assertIn("Ship notes", mail.outbox[0].subject)
        self.assertIn("This month", mail.outbox[0].alternatives[0][0])

    def test_all_audience_includes_paused_subscribers(self):
        from django.core import mail

        from apps.content.models.newsletter import NewsletterCampaign
        from apps.content.services.newsletter import send_campaign

        campaign = self._campaign(audience_type=NewsletterCampaign.ALL)
        self.assertEqual(send_campaign(campaign, force_now=True), 3)
        self.assertEqual(len(mail.outbox), 3)

    def test_specific_audience_uses_the_custom_selection(self):
        from django.core import mail

        from apps.content.models.newsletter import NewsletterCampaign
        from apps.content.services.newsletter import send_campaign

        campaign = self._campaign(audience_type=NewsletterCampaign.SPECIFIC)
        campaign.recipients.set([self.active_b])
        self.assertEqual(send_campaign(campaign, force_now=True), 1)
        self.assertEqual(mail.outbox[0].to, ["b@custom-platform.com"])

    def test_scheduled_campaign_is_not_due_before_its_date(self):
        from datetime import timedelta

        from django.utils import timezone

        from apps.content.models.newsletter import NewsletterCampaign
        from apps.content.services.newsletter import send_due_campaigns

        self._campaign(
            schedule_type=NewsletterCampaign.SCHEDULED,
            scheduled_date=timezone.now() + timedelta(days=1),
        )
        self.assertEqual(send_due_campaigns()["sent"], 0)

    def test_due_campaigns_send_past_due_and_immediate(self):
        from datetime import timedelta

        from django.core import mail
        from django.utils import timezone

        from apps.content.models.newsletter import NewsletterCampaign
        from apps.content.services.newsletter import send_due_campaigns

        self._campaign(title="Past due", schedule_type=NewsletterCampaign.SCHEDULED,
                       scheduled_date=timezone.now() - timedelta(hours=1))
        self._campaign(title="Immediate one")
        self._campaign(title="Still draft", schedule_type=NewsletterCampaign.DRAFT)
        result = send_due_campaigns()
        self.assertEqual(len(result["campaigns"]), 2)
        self.assertEqual(result["sent"], 4)  # 2 campaigns × 2 active subscribers
        self.assertEqual(len(mail.outbox), 4)

    def test_reuse_schedule_follows_the_referenced_campaign(self):
        from datetime import timedelta

        from django.utils import timezone

        from apps.content.models.newsletter import NewsletterCampaign
        from apps.content.services.newsletter import send_due_campaigns

        anchor = self._campaign(
            title="Anchor", schedule_type=NewsletterCampaign.SCHEDULED,
            scheduled_date=timezone.now() + timedelta(days=2),
        )
        follower = self._campaign(
            title="Follower", schedule_type=NewsletterCampaign.REUSE, reuse_from=anchor,
        )
        self.assertEqual(follower.resolve_scheduled_at(), anchor.scheduled_date)
        self.assertEqual(send_due_campaigns()["sent"], 0)

        anchor.scheduled_date = timezone.now() - timedelta(minutes=5)
        anchor.save(update_fields=["scheduled_date"])
        self.assertEqual(len(send_due_campaigns()["campaigns"]), 2)

    def test_preview_renders_the_campaign_body(self):
        campaign = self._campaign()
        context = campaign.get_preview_context(None)
        self.assertEqual(context["campaign_title"], "Ship notes")
        template = campaign.get_preview_template(None)
        self.assertEqual(template, "newsletter/email/campaign.html")
        from django.template.loader import render_to_string

        html = render_to_string(template, context)
        self.assertIn("This month", html)

    def test_test_send_targets_only_explicit_addresses(self):
        from django.core import mail

        from apps.content.services.newsletter import send_campaign_test

        campaign = self._campaign()
        sent = send_campaign_test(campaign, ["qa@custom-platform.com"])
        self.assertEqual(sent, 1)
        self.assertEqual(mail.outbox[0].to, ["qa@custom-platform.com"])
        self.assertTrue(mail.outbox[0].subject.startswith("[TEST]"))
        campaign.refresh_from_db()
        self.assertIsNone(campaign.sent_date)

    def test_default_template_was_seeded(self):
        from apps.content.models.newsletter import NewsletterTemplate

        template = NewsletterTemplate.default()
        self.assertIsNotNone(template)
        self.assertEqual(template.html_template, "newsletter/email/campaign.html")


class SiteSettingsContractTestCase(TestCase):
    """The settings audit contract: served fields work, goal-less ones are gone."""

    @classmethod
    def setUpTestData(cls):
        from wagtail.models import Site

        from apps.content.models.settings import SiteSettings

        SiteSettings.objects.all().delete()
        cls.settings = SiteSettings.objects.create(
            site=Site.objects.first(),
            footer_text_secondary="Proudly built in MENA",
            footer_banner_enabled=True,
            footer_banner_text="<strong>Launch week</strong>",
            footer_banner_style="offer",
            newsletter_prompt="Ship notes, once a month.",
            google_tag_manager_id="GTM-TEST123",
        )

    def _payload(self):
        response = self.client.get("/apis/site/settings/")
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_currency_defaults_to_the_django_fallback(self):
        self.assertEqual(self._payload()["currency"], "USD")

    def test_editor_currency_is_served_and_used_by_the_cart(self):
        from apps.content.models.settings import SiteSettings

        SiteSettings.objects.filter(pk=self.settings.pk).update(currency="eur")
        self.assertEqual(self._payload()["currency"], "EUR")

        cart = self.client.get("/apis/ecomm/cart/").json()["cart"]
        self.assertEqual(cart["currency"], "EUR")
        self.assertEqual(cart["total"], "0.00")

    def test_newly_served_footer_and_banner_fields_round_trip(self):
        data = self._payload()
        self.assertEqual(data["footer_text_secondary"], "Proudly built in MENA")
        self.assertTrue(data["footer_banner_enabled"])
        self.assertEqual(data["footer_banner_text"], "<strong>Launch week</strong>")
        self.assertEqual(data["footer_banner_style"], "offer")
        self.assertEqual(data["newsletter_prompt"], "Ship notes, once a month.")

    def test_analytics_fields_are_served(self):
        data = self._payload()
        self.assertEqual(data["google_tag_manager_id"], "GTM-TEST123")
        self.assertIn("google_analytics_id", data)
        self.assertIn("analytics_provider", data)

    def test_goal_less_brand_theme_and_chat_fields_are_absent(self):
        data = self._payload()
        for removed in (
            "primary_color",
            "accent_color",
            "theme",
            "chat_enabled",
            "chat_provider",
            "chat_widget_id",
        ):
            self.assertNotIn(removed, data, f"{removed} should be commented out")

    def test_duplicate_fusion_branding_model_is_removed(self):
        from django.apps import apps
        from wagtail.snippets.models import get_snippet_models

        with self.assertRaises(LookupError):
            apps.get_model("content", "FusionBranding")
        self.assertNotIn(
            "FusionBranding", {model.__name__ for model in get_snippet_models()}
        )

    def test_removed_site_settings_fields_are_gone_from_the_model(self):
        from apps.content.models.settings import SiteSettings

        field_names = {field.name for field in SiteSettings._meta.get_fields()}
        for removed in (
            "primary_color",
            "accent_color",
            "theme_mode",
            "theme_font",
            "theme_radius",
            "theme_density",
            "reduced_motion_default",
            "chat_enabled",
            "chat_provider",
            "chat_widget_id",
        ):
            self.assertNotIn(removed, field_names)


class RenderRoadProbeTestCase(TestCase):
    """The three accepted render roads stay reachable (Docker-free probe)."""

    @classmethod
    def setUpTestData(cls):
        SeedCommand().handle()

    def _probe(self):
        from django.test import Client

        from apps.pages.management.commands.render_road_probe import Command

        command = Command()
        client = Client()
        return [
            command._probe_full_html(client),
            command._probe_fragment(client),
            command._probe_json(client),
        ]

    def test_all_three_roads_pass(self):
        for result in self._probe():
            self.assertTrue(result["ok"], f"{result['road']}: {result['detail']}")

    def test_fragment_road_is_not_a_full_document(self):
        from django.test import Client

        response = Client().get(
            "/fragment/pages/home/", HTTP_HX_REQUEST="true", HTTP_HOST="localhost"
        )
        self.assertEqual(response.status_code, 200)
        body = response.content.decode("utf-8", "replace").lower()
        self.assertNotIn("<html", body)
        self.assertNotIn("<body", body)


class BlogModerationFlowTestCase(TestCase):
    """End-to-end render smoke: submit → pending → staff approve → published.

    Exercises the real HTTP contract (no direct model calls) so the whole
    moderation road is proven: a signed-in author submits, the article is
    forced ``pending``, it stays invisible on the public list, a non-moderator
    is refused, and a staff moderator publishes it through the queue.
    """

    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model

        User = get_user_model()
        cls.author = User.objects.create_user(
            username="author@custom-platform.com",
            email="author@custom-platform.com",
            password="author-pass-123",
        )
        cls.moderator = User.objects.create_user(
            username="mod@custom-platform.com",
            email="mod@custom-platform.com",
            password="mod-pass-123",
            is_staff=True,
        )

    def _submit(self):
        self.client.force_login(self.author)
        return self.client.post(
            "/components/blog/submit/",
            {"title": "A moderated launch note", "summary": "Draft summary",
             "body": "<p>The body of the submission.</p>",
             # A crafted payload cannot self-publish: the view ignores it.
             "status": "published"},
        )

    def test_submit_forces_pending_and_hides_from_public(self):
        from plugins.blog.models import Article

        response = self._submit()
        self.assertEqual(response.status_code, 302)
        article = Article.objects.get(slug="a-moderated-launch-note")
        self.assertEqual(article.status, Article.PENDING)
        self.assertEqual(article.author_id, self.author.pk)
        self.assertIsNotNone(article.submitted_at)
        # Not on the public list yet.
        public = self.client.get("/components/blog/")
        self.assertNotIn(b"A moderated launch note", public.content)
        # Anonymous cannot preview the pending detail.
        self.client.logout()
        article = Article.objects.get(pk=article.pk)
        self.assertEqual(self.client.get(f"/components/blog/articles/{article.slug}/").status_code, 404)

    def test_non_moderator_cannot_reach_approval(self):
        from plugins.blog.models import Article

        self._submit()
        article = Article.objects.get(slug="a-moderated-launch-note")
        self.client.force_login(self.author)
        self.assertEqual(self.client.get("/components/blog/moderation/").status_code, 403)
        response = self.client.post(
            f"/components/blog/moderation/{article.pk}/", {"action": "approve"}
        )
        self.assertEqual(response.status_code, 403)
        article.refresh_from_db()
        self.assertEqual(article.status, Article.PENDING)

    def test_staff_moderator_approves_and_publishes(self):
        from plugins.blog.models import Article

        self._submit()
        article = Article.objects.get(slug="a-moderated-launch-note")
        self.client.force_login(self.moderator)

        queue = self.client.get("/components/blog/moderation/")
        self.assertEqual(queue.status_code, 200)
        self.assertIn(b"A moderated launch note", queue.content)

        response = self.client.post(
            f"/components/blog/moderation/{article.pk}/", {"action": "approve"}
        )
        self.assertEqual(response.status_code, 302)
        article.refresh_from_db()
        self.assertEqual(article.status, Article.PUBLISHED)
        self.assertEqual(article.reviewer_id, self.moderator.pk)
        self.assertIsNotNone(article.published_at)

        # Now public on both roads.
        self.client.logout()
        public = self.client.get("/components/blog/")
        self.assertEqual(public.status_code, 200)
        self.assertIn(b"A moderated launch note", public.content)
        detail = self.client.get(f"/components/blog/articles/{article.slug}/")
        self.assertEqual(detail.status_code, 200)
        self.assertIn(b"The body of the submission.", detail.content)

    def test_staff_moderator_can_reject_with_reason(self):
        from plugins.blog.models import Article

        self._submit()
        article = Article.objects.get(slug="a-moderated-launch-note")
        self.client.force_login(self.moderator)
        response = self.client.post(
            f"/components/blog/moderation/{article.pk}/",
            {"action": "reject", "reason": "Needs a source."},
        )
        self.assertEqual(response.status_code, 302)
        article.refresh_from_db()
        self.assertEqual(article.status, Article.REJECTED)
        self.assertEqual(article.rejection_reason, "Needs a source.")


class NavigationSeedTestCase(TestCase):
    """``seed_navigation`` materialises the shipped nav contract for editors."""

    @classmethod
    def setUpTestData(cls):
        SeedCommand().handle()
        run_navigation_seed()

    def test_header_and_footer_menus_exist(self):
        from apps.content.models.navigation import NavigationMenu

        assert NavigationMenu.objects.filter(slug="header").exists()
        assert NavigationMenu.objects.filter(slug="footer").exists()

    def test_header_menu_matches_the_rendered_fallback_contract(self):
        """Seeding reproduces the full computed nav — including tree children."""
        from django_fusion.routes.core.landing import Landing

        from apps.content.models.navigation import navigation_menu_items
        from core.site import LandingModule

        fallback = Landing.get_navigation_context(LandingModule(), None)
        seeded = navigation_menu_items("header", visible_only=False)

        assert [item["label"] for item in seeded] == [item["label"] for item in fallback]
        for expected, actual in zip(fallback, seeded):
            self.assertEqual(actual["href"], expected["href"], expected["label"])
            self.assertEqual(
                [child["label"] for child in actual["children"]],
                [child["label"] for child in expected["children"]],
                expected["label"],
            )

    def test_seed_navigation_is_idempotent(self):
        from apps.content.models.navigation import NavigationLink

        before = NavigationLink.objects.count()
        run_navigation_seed()
        run_navigation_seed()
        self.assertEqual(NavigationLink.objects.count(), before)

    def test_footer_menu_carries_the_community_links(self):
        from apps.content.models.navigation import navigation_menu_items

        hrefs = {item["href"] for item in navigation_menu_items("footer", visible_only=False)}
        self.assertIn("https://github.com/mammhoud", hrefs)
        self.assertIn("/privacy/", hrefs)

    def test_footer_link_groups_are_materialised_on_site_settings(self):
        from apps.content.models.settings import SiteSettings

        site = SiteSettings.objects.first()
        titles = [group.title for group in site.footer_link_groups.all()]
        self.assertEqual(titles, ["Platform", "Resources", "Community"])

    def test_navigation_api_serves_the_seeded_header_menu(self):
        response = self.client.get("/apis/navigation/")
        self.assertEqual(response.status_code, 200)
        labels = [item["label"] for item in response.json()["nav_items"]]
        self.assertIn("Tools", labels)
        self.assertIn("Services", labels)
        # Footer-only entries stay out of the header response.
        self.assertNotIn("Privacy Policy", labels)


class MfaAuthTestCase(TestCase):
    """Branded two-factor + passkey journey on top of mandatory email verification.

    Covers the whole MFA auth path: unverified logins are blocked, TOTP can be
    activated from the branded page, subsequent logins hit the branded 2FA
    challenge, and every manage page (index, totp, webauthn, recovery codes,
    reauthenticate) renders inside the auth-card shell with the fido2 wiring
    intact.
    """

    def _create_user(self, email, verified=True):
        """Create a user with an optional verified primary email address."""
        from allauth.account.models import EmailAddress
        from django.contrib.auth import get_user_model

        user = get_user_model().objects.create_user(email, email, "pass-1234")
        if verified:
            EmailAddress.objects.create(
                user=user, email=email, verified=True, primary=True
            )
        return user

    def _totp_code(self, secret):
        """RFC-6238 TOTP code for the current time step (allauth's own primitives)."""
        import time

        from allauth.mfa import app_settings as mfa_settings
        from allauth.mfa.totp.internal.auth import format_hotp_value, hotp_value

        counter = int(time.time()) // mfa_settings.TOTP_PERIOD
        return format_hotp_value(hotp_value(secret, counter))

    def test_unverified_login_blocked(self):
        """Mandatory verification: an unverified email cannot log in via the API."""
        self._create_user("unverified@custom-platform.com", verified=False)

        response = self.client.post(
            "/api/auth/browser/v1/auth/login",
            data='{"email": "unverified@custom-platform.com", "password": "pass-1234"}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401, response.content[:300])
        flows = response.json()["data"]["flows"]
        self.assertIn(
            {"id": "verify_email", "is_pending": True},
            flows,
        )
        # The session stays anonymous.
        session = self.client.get("/api/auth/browser/v1/auth/session")
        self.assertEqual(session.status_code, 401)

        # The server-rendered “verification sent” page is branded too.
        response = self.client.get("/accounts/confirm-email/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "auth-card")

    def test_totp_activate_and_2fa_challenge_full_flow(self):
        """Activate TOTP from the branded page, then complete a 2FA login."""
        from allauth.mfa.models import Authenticator

        user = self._create_user("totp@custom-platform.com")
        # A real login marks the session as recently authenticated, which the
        # TOTP activation view requires (force_login would bounce to reauth).
        self.client.post(
            "/accounts/login/",
            {"login": "totp@custom-platform.com", "password": "pass-1234"},
        )

        # The branded activation page carries the QR + secret.
        response = self.client.get("/accounts/2fa/totp/activate/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "auth-card")
        self.assertContains(response, "Authenticator secret")
        secret = response.context["form"].secret

        response = self.client.post(
            "/accounts/2fa/totp/activate/", {"code": self._totp_code(secret)}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Authenticator.objects.filter(user=user, type="totp").exists())
        self.client.logout()

        # The next login is routed through the branded 2FA challenge.
        response = self.client.post(
            "/accounts/login/",
            {"login": "totp@custom-platform.com", "password": "pass-1234"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/accounts/2fa/authenticate/")

        response = self.client.get("/accounts/2fa/authenticate/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Two-factor authentication")
        self.assertContains(response, "auth-card")

        response = self.client.post(
            "/accounts/2fa/authenticate/", {"code": self._totp_code(secret)}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/")

        session = self.client.get("/api/auth/browser/v1/auth/session")
        self.assertEqual(session.status_code, 200)
        self.assertTrue(session.json()["meta"]["is_authenticated"])

    def test_branded_mfa_manage_pages_render(self):
        """Every 2FA/passkey manage page renders in the branded auth card."""
        user = self._create_user("mfa@custom-platform.com")
        # A real login marks the session as recently authenticated, which the
        # WebAuthn add view requires (force_login would redirect to reauth).
        self.client.post(
            "/accounts/login/",
            {"login": "mfa@custom-platform.com", "password": "pass-1234"},
        )
        for path in (
            "/accounts/2fa/",
            "/accounts/2fa/totp/activate/",
            "/accounts/2fa/webauthn/add/",
            "/accounts/2fa/recovery-codes/generate/",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200, path)
                self.assertContains(response, "auth-card")

        # The passkey add page keeps the fido2 JS wiring + onload config.
        response = self.client.get("/accounts/2fa/webauthn/add/")
        self.assertContains(response, "mfa_webauthn_add")
        self.assertContains(response, "webauthn.js")
        self.assertContains(response, "js_data")

        # The security hub links to the 2FA management page.
        response = self.client.get("/accounts/password/change/")
        self.assertContains(response, "/accounts/2fa/")

    def test_reauthenticate_redirects_to_branded_confirm_access(self):
        """Sessions without a recent auth record must reauthenticate before
        adding keys — and the reauthenticate page renders branded."""
        from allauth.account.internal.flows.login import AUTHENTICATION_METHODS_SESSION_KEY

        user = self._create_user("reauth@custom-platform.com")
        self.client.post(
            "/accounts/login/",
            {"login": "reauth@custom-platform.com", "password": "pass-1234"},
        )

        # Activate TOTP in this session, then drop the auth record so the
        # next sensitive action demands reauthentication.
        response = self.client.get("/accounts/2fa/totp/activate/")
        secret = response.context["form"].secret
        self.client.post(
            "/accounts/2fa/totp/activate/", {"code": self._totp_code(secret)}
        )
        session = self.client.session
        session.pop(AUTHENTICATION_METHODS_SESSION_KEY, None)
        session.save()

        # Adding a key now demands reauthentication.
        response = self.client.get("/accounts/2fa/webauthn/add/")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith("/accounts/reauthenticate/"))

        response = self.client.get("/accounts/reauthenticate/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Confirm access")
        self.assertContains(response, "auth-card")

    def test_webauthn_list_renders_with_keys(self):
        """The security-key list shows a created key with the passkey badge."""
        from allauth.mfa.models import Authenticator

        user = self._create_user("keys@custom-platform.com")
        Authenticator.objects.create(
            user=user,
            type="webauthn",
            data={
                "credential": {
                    "id": "abc123",
                    "public_key": "def456",
                    "sign_count": 0,
                },
                "name": "MacBook Touch ID",
            },
        )
        self.client.force_login(user)

        response = self.client.get("/accounts/2fa/webauthn/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Security keys")
        self.assertContains(response, "MacBook Touch ID")
        self.assertContains(response, "auth-card")


class ContactNotificationTaskTests(TestCase):
    """Contact requests must reach the admin inbox, not just the snippet table."""

    def setUp(self):
        # The submit endpoint is throttled through the shared cache.
        cache.clear()

    def _submission(self):
        from apps.content.models.contact import ContactSubmission

        return ContactSubmission.objects.create(
            form_id="landing-contact",
            page_title="Contact page",
            page_url="http://testserver/contact/",
            submitted_data={
                "name": "Nadia",
                "email": "nadia@example.com",
                "topic": "partnership",
                "message": "Can we discuss the awards programme?",
            },
        )

    def test_task_emails_configured_admins(self):
        from django.core import mail

        from plugins.workers.email_tasks import send_contact_form_notification

        submission = self._submission()
        with self.settings(ADMINS=[("Site admin", "admin@custom-platform.com")]):
            send_contact_form_notification(submission.pk)

        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ["admin@custom-platform.com"])
        self.assertIn("New submission: Contact page", message.subject)
        self.assertIn("Nadia", message.body)
        self.assertIn("partnership", message.body)
        self.assertIn("http://testserver/contact/", message.body)

    def test_contact_submit_enqueues_admin_notification(self):
        from unittest.mock import patch

        from apps.content.models.contact import ContactSubmission

        with patch("plugins.workers.email_tasks.send_contact_form_notification.send") as mock_send:
            response = self.client.post(
                "/fragment/contact/",
                data='{"name": "Nadia", "email": "nadia@example.com", "message": "A sufficiently long message."}',
                content_type="application/json",
            )

        self.assertEqual(response.status_code, 200)
        submission = ContactSubmission.objects.get(form_id="landing-contact")
        mock_send.assert_called_once_with(submission.pk)

    def test_contact_submit_falls_back_when_broker_is_unavailable(self):
        """No broker must not mean no admin email — use the direct mail path."""
        from unittest.mock import patch

        from django.core import mail

        with patch(
            "plugins.workers.email_tasks.send_contact_form_notification.send",
            side_effect=ConnectionError("broker down"),
        ):
            with self.settings(ADMINS=[("Site admin", "admin@custom-platform.com")]):
                response = self.client.post(
                    "/fragment/contact/",
                    data='{"name": "Nadia", "email": "nadia@example.com", "message": "A sufficiently long message."}',
                    content_type="application/json",
                )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["admin@custom-platform.com"])


class AdminPanelSmokeTests(TestCase):
    """The Wagtail admin must expose its dashboard and the content review queues."""

    def test_dashboard_and_content_queues_render_for_staff(self):
        from django.contrib.auth import get_user_model
        from django.urls import reverse

        staff = get_user_model().objects.create_superuser(
            "admin-smoke@custom-platform.com",
            "admin-smoke@custom-platform.com",
            "pass-1234",
        )
        self.client.force_login(staff)

        dashboard = self.client.get(reverse("wagtailadmin_home"))
        self.assertEqual(dashboard.status_code, 200)
        self.assertContains(dashboard, "Custom Platforms")

        for url_name in (
            "wagtailsnippets_content_contactsubmission:list",
            "wagtailsnippets_content_newslettersubscriber:list",
            "wagtailsnippets_content_newslettercampaign:list",
        ):
            with self.subTest(url_name=url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 200)

        broadcast = self.client.get("/admin/newsletter/broadcast/")
        self.assertEqual(broadcast.status_code, 200)
        self.assertContains(broadcast, "Email subscribers")


class WeeklyStatsTaskTests(TestCase):
    """The scheduled weekly report reads the real subscriber model and sends."""

    def test_background_tasks_are_registered_and_scheduled(self):
        from django_fusion.tasks.registry import task_registry

        names = set(task_registry.list_tasks())
        for name in (
            "plugins.workers.email_tasks.send_contact_form_notification",
            "plugins.workers.email_tasks.send_weekly_site_stats",
            "plugins.workers.email_tasks.send_scheduled_newsletters",
            "structa.email.send",
        ):
            self.assertIn(name, names)

        scheduled = {entry.name: entry for entry in task_registry.scheduled_tasks()}
        self.assertEqual(
            scheduled["plugins.workers.email_tasks.send_weekly_site_stats"].schedule,
            "0 8 * * 1",
        )
        self.assertEqual(
            scheduled["plugins.workers.email_tasks.send_scheduled_newsletters"].schedule,
            "*/5 * * * *",
        )

    def test_task_center_renders_for_authenticated_users(self):
        from django.contrib.auth import get_user_model

        from apps.tasks.models import TaskExecution

        TaskExecution.objects.create(
            task_name="smoke.task",
            queue_name="email",
            site_name="structa-main",
            status="finished",
        )
        user = get_user_model().objects.create_user(
            "tasks@custom-platform.com", "tasks@custom-platform.com", "pass-1234"
        )
        self.client.force_login(user)
        response = self.client.get("/tasks/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Task")
        self.assertContains(response, "smoke.task")

    def test_weekly_stats_emails_admins(self):
        from django.core import mail

        from apps.content.models.contact import ContactSubmission
        from apps.content.models.newsletter import NewsletterSubscriber
        from plugins.workers.email_tasks import send_weekly_site_stats

        NewsletterSubscriber.objects.create(email="weekly@custom-platform.com")
        ContactSubmission.objects.create(
            form_id="landing-contact",
            page_title="Contact page",
            submitted_data={"name": "Weekly", "message": "A request."},
        )
        with self.settings(ADMINS=[("Site admin", "stats@custom-platform.com")]):
            send_weekly_site_stats()

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["stats@custom-platform.com"])
        self.assertIn("Weekly Stats", mail.outbox[0].subject)
        self.assertIn("New newsletter subscribers: 1", mail.outbox[0].body)
        self.assertIn("New form submissions: 1", mail.outbox[0].body)


class SignupEmailApprovalFlowTests(TestCase):
    """Signup sends the verification email, and confirming it approves login."""

    def test_signup_sends_confirmation_and_confirmed_login_works(self):
        import re
        from urllib.parse import unquote, urlparse

        from allauth.account.models import EmailAddress
        from django.core import mail

        email = "signup-flow@custom-platform.com"
        password = "Strong-signup-2026!"

        response = self.client.post(
            "/accounts/signup/",
            {"email": email, "password1": password, "password2": password},
        )
        self.assertEqual(response.status_code, 302, response.content[:500])
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, [email])
        self.assertIn("Custom Platforms", message.subject)

        html = message.alternatives[0][0]
        match = re.search(r"https?://[^\s\"']+/accounts/confirm-email/[^\s\"']+", html)
        self.assertIsNotNone(match, "confirmation email must carry a confirm link")
        confirm_path = unquote(urlparse(match.group(0).replace("&amp;", "&")).path)
        confirm_page = self.client.get(confirm_path)
        self.assertEqual(confirm_page.status_code, 200)
        # allauth's confirmation page owns a POST button; GET alone must not
        # verify the address.
        confirmed = self.client.post(confirm_path)
        self.assertIn(confirmed.status_code, (200, 302))

        address = EmailAddress.objects.get(email=email)
        self.assertTrue(address.verified)

        login = self.client.post(
            "/accounts/login/", {"login": email, "password": password}
        )
        self.assertEqual(login.status_code, 302, login.content[:500])
        self.assertEqual(login["Location"], "/")


class CoursesToWebinarsRedirectTests(TestCase):
    """W1 rename: the retired /courses/ URLs 301 to the webinar library."""

    @classmethod
    def setUpTestData(cls):
        SeedCommand().handle()

    def test_courses_root_redirects_permanently(self):
        response = self.client.get("/courses/")
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/webinars/")

    def test_courses_detail_redirects_permanently(self):
        response = self.client.get("/courses/ship-django-products/")
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/webinars/ship-django-products/")

    def test_courses_redirect_keeps_the_query_string(self):
        response = self.client.get("/courses/", {"lang": "fr"})
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/webinars/?lang=fr")

    def test_learning_redirects_to_the_library(self):
        response = self.client.get("/learning/")
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/webinars/")

    def test_library_page_carries_webinar_copy(self):
        response = self.client.get("/webinars/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The webinar library")
        self.assertNotContains(response, "Research, from protocol to publication")
        self.assertNotContains(response, "Practical sessions between the big days")


class ProductCatalogueLanguageTestCase(TestCase):
    """One catalog card per product, in the reader's language.

    Product snippet language variants are linked through ``detail_slug``; the
    shop grid and /apis/products/ must show the variant for the active language
    (English when that translation is missing) instead of listing both rows.
    """

    def setUp(self):
        from apps.content.models.products import Product

        Product.objects.create(
            title="Langsel Cup", slug="langsel-cup", language="en", price=10, is_published=True
        )
        Product.objects.create(
            title="كأس لانغسل", slug="langsel-cup-ar", detail_slug="langsel-cup",
            language="ar", price=10, is_published=True,
        )
        Product.objects.create(
            title="Langsel Medal", slug="langsel-medal", language="en", price=5, is_published=True
        )

    @staticmethod
    def _key(row):
        return row.detail_slug or row.slug

    def test_catalog_returns_one_row_per_product(self):
        from apps.content.models.products import Product

        rows = Product.catalog("ar")
        keys = [self._key(row) for row in rows]
        self.assertEqual(len(keys), len(set(keys)), "a product appeared twice")
        ours = {self._key(row) for row in rows} & {"langsel-cup", "langsel-medal"}
        self.assertEqual(ours, {"langsel-cup", "langsel-medal"})

    def test_catalog_prefers_the_requested_language(self):
        from apps.content.models.products import Product

        en_cup = next(r for r in Product.catalog("en") if self._key(r) == "langsel-cup")
        ar_cup = next(r for r in Product.catalog("ar") if self._key(r) == "langsel-cup")
        self.assertEqual(en_cup.language, "en")
        self.assertEqual(ar_cup.language, "ar")

    def test_catalog_falls_back_to_english_for_untranslated_products(self):
        from apps.content.models.products import Product

        medal = next(r for r in Product.catalog("ar") if self._key(r) == "langsel-medal")
        self.assertEqual(medal.language, "en")
        self.assertEqual(medal.title, "Langsel Medal")

    def test_shop_items_follow_the_active_site_language(self):
        from django.utils import translation

        from apps.pages.models import ShopPage

        with translation.override("ar"):
            ar_items = [i for i in ShopPage().get_shop_items() if i["slug"] in {"langsel-cup", "langsel-cup-ar"}]
        with translation.override("en"):
            en_items = [i for i in ShopPage().get_shop_items() if i["slug"] in {"langsel-cup", "langsel-cup-ar"}]

        self.assertEqual(len(ar_items), 1, "the Arabic and English rows both rendered")
        self.assertEqual(len(en_items), 1)
        self.assertEqual(ar_items[0]["title"], "كأس لانغسل")
        self.assertEqual(en_items[0]["title"], "Langsel Cup")


class NewsletterAbuseProtectionTestCase(TestCase):
    """Public signup abuse controls: per-IP throttle and honeypot field."""

    def setUp(self):
        # The throttle lives in the shared cache — clear it so counters from
        # other tests never decide this one.
        cache.clear()

    def _post(self, email="abuse@custom-platform.com", ip="127.0.0.1", forwarded=None, **extra):
        headers = {"REMOTE_ADDR": ip}
        if forwarded is not None:
            headers["HTTP_X_FORWARDED_FOR"] = forwarded
        return self.client.post(
            "/api/newsletter/subscribe/",
            {"email": email, **extra},
            **headers,
        )

    def test_honeypot_submission_is_answered_but_not_stored(self):
        """A filled honeypot looks like success to the bot and stores nothing."""
        from apps.content.models.newsletter import NewsletterSubscriber

        response = self._post(website="https://spam.example")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertFalse(
            NewsletterSubscriber.objects.filter(email="abuse@custom-platform.com").exists()
        )

    def test_honeypot_submission_sends_no_welcome_email(self):
        from django.core import mail

        self._post(website="spam")
        self.assertEqual(len(mail.outbox), 0)

    def test_one_client_is_throttled_after_the_limit(self):
        from apps.content.models.newsletter import NewsletterSubscriber
        from core.abuse import NEWSLETTER_SIGNUP_LIMIT

        for index in range(NEWSLETTER_SIGNUP_LIMIT):
            response = self._post(email=f"burst{index}@custom-platform.com")
            self.assertEqual(response.status_code, 200, index)

        blocked = self._post(email="burst-final@custom-platform.com")
        self.assertEqual(blocked.status_code, 429)
        self.assertFalse(blocked.json()["success"])
        self.assertFalse(
            NewsletterSubscriber.objects.filter(email="burst-final@custom-platform.com").exists()
        )

    def test_throttled_htmx_post_still_gets_a_fragment(self):
        from core.abuse import NEWSLETTER_SIGNUP_LIMIT

        for index in range(NEWSLETTER_SIGNUP_LIMIT):
            self._post(email=f"htmx{index}@custom-platform.com")

        response = self.client.post(
            "/api/newsletter/subscribe/",
            {"email": "htmx-final@custom-platform.com"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Too many", response.content)

    def test_throttle_is_per_client_ip(self):
        from core.abuse import NEWSLETTER_SIGNUP_LIMIT

        for index in range(NEWSLETTER_SIGNUP_LIMIT + 1):
            self._post(email=f"ippy{index}@custom-platform.com", ip="10.0.0.1")

        # The flooder is capped; a different address still gets through.
        blocked = self._post(email="other-flood@custom-platform.com", ip="10.0.0.1")
        self.assertEqual(blocked.status_code, 429)
        allowed = self._post(email="someone-else@custom-platform.com", ip="10.0.0.2")
        self.assertEqual(allowed.status_code, 200)
        self.assertTrue(allowed.json()["success"])

    # ── Client IP behind Traefik ──────────────────────────────────────────
    # The proxy is the peer for every visitor, so REMOTE_ADDR alone would put
    # the whole site in one bucket. These cases pin the resolution rules.

    def test_client_ip_reads_the_forwarded_chain_from_a_proxy_peer(self):
        from django.test import RequestFactory

        from core.abuse import client_ip

        request_factory = RequestFactory()
        proxied = request_factory.post(
            "/",
            REMOTE_ADDR="172.18.0.5",
            # client-supplied spoof, the real visitor, then the proxy itself
            HTTP_X_FORWARDED_FOR="203.0.113.4, 198.51.100.7, 172.18.0.5",
        )
        self.assertEqual(client_ip(proxied), "198.51.100.7")

        direct = request_factory.post(
            "/", REMOTE_ADDR="198.51.100.50", HTTP_X_FORWARDED_FOR="203.0.113.4"
        )
        self.assertEqual(client_ip(direct), "198.51.100.50")

    def test_proxied_visitors_get_separate_buckets(self):
        """One visitor through Traefik no longer caps everyone else."""
        from core.abuse import NEWSLETTER_SIGNUP_LIMIT

        proxy = "172.18.0.5"
        for index in range(NEWSLETTER_SIGNUP_LIMIT):
            response = self._post(
                email=f"proxied-a{index}@custom-platform.com",
                ip=proxy,
                forwarded="198.51.100.7",
            )
            self.assertEqual(response.status_code, 200, index)

        blocked = self._post(
            email="proxied-a-final@custom-platform.com", ip=proxy, forwarded="198.51.100.7"
        )
        self.assertEqual(blocked.status_code, 429)

        # A different visitor shares the proxy address but not the bucket.
        other = self._post(
            email="proxied-b@custom-platform.com", ip=proxy, forwarded="198.51.100.8"
        )
        self.assertEqual(other.status_code, 200)
        self.assertTrue(other.json()["success"])

    def test_spoofed_forwarded_entries_do_not_reset_the_bucket(self):
        """Traefik appends the real peer; prepended addresses are not counted."""
        from core.abuse import NEWSLETTER_SIGNUP_LIMIT

        proxy = "172.18.0.5"
        for index in range(NEWSLETTER_SIGNUP_LIMIT):
            self._post(
                email=f"spoof{index}@custom-platform.com",
                ip=proxy,
                forwarded=f"203.0.113.{index + 1}, 198.51.100.7, {proxy}",
            )

        blocked = self._post(
            email="spoof-final@custom-platform.com",
            ip=proxy,
            forwarded=f"203.0.113.250, 198.51.100.7, {proxy}",
        )
        self.assertEqual(blocked.status_code, 429)

    def test_forwarded_header_is_ignored_from_an_untrusted_peer(self):
        """A direct caller cannot pick a fresh bucket by sending the header."""
        from core.abuse import NEWSLETTER_SIGNUP_LIMIT

        for index in range(NEWSLETTER_SIGNUP_LIMIT):
            self._post(
                email=f"direct{index}@custom-platform.com",
                ip="198.51.100.50",
                forwarded=f"203.0.113.{index + 1}",
            )

        blocked = self._post(
            email="direct-final@custom-platform.com",
            ip="198.51.100.50",
            forwarded="203.0.113.99",
        )
        self.assertEqual(blocked.status_code, 429)


class ContactAbuseProtectionTestCase(TestCase):
    """Public contact form: per-IP throttle, honeypot, and the stored IP."""

    payload = {
        "name": "Nadia",
        "email": "nadia@example.com",
        "topic": "partnership",
        "subject": "Awards programme",
        "message": "A sufficiently long message.",
    }

    def setUp(self):
        cache.clear()

    def _post(self, ip="127.0.0.1", forwarded=None, **overrides):
        data = {**self.payload, **overrides}
        headers = {"REMOTE_ADDR": ip}
        if forwarded is not None:
            headers["HTTP_X_FORWARDED_FOR"] = forwarded
        return self.client.post(
            "/fragment/contact/",
            data=json.dumps(data),
            content_type="application/json",
            **headers,
        )

    def test_honeypot_submission_is_answered_but_not_stored(self):
        """A bot gets a success answer; no audit row is written."""
        from apps.content.models.contact import ContactSubmission

        response = self._post(website="https://spam.example")
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(
            response.content,
            {"success": True, "message": "Thanks, Nadia! We'll be in touch."},
        )
        self.assertFalse(ContactSubmission.objects.exists())

    def test_honeypot_submission_enqueues_no_admin_notification(self):
        from unittest.mock import patch

        with patch(
            "plugins.workers.email_tasks.send_contact_form_notification.send"
        ) as mock_send:
            response = self._post(website="spam")

        self.assertEqual(response.status_code, 200)
        mock_send.assert_not_called()

    def test_one_client_is_throttled_after_the_limit(self):
        from apps.content.models.contact import ContactSubmission
        from core.abuse import CONTACT_SUBMIT_LIMIT

        for index in range(CONTACT_SUBMIT_LIMIT):
            response = self._post(subject=f"Message {index}")
            self.assertEqual(response.status_code, 200, index)

        blocked = self._post(subject="One too many")
        self.assertEqual(blocked.status_code, 429)
        self.assertFalse(blocked.json()["success"])
        self.assertEqual(ContactSubmission.objects.count(), CONTACT_SUBMIT_LIMIT)

    def test_throttled_htmx_post_still_gets_a_fragment(self):
        from core.abuse import CONTACT_SUBMIT_LIMIT

        for index in range(CONTACT_SUBMIT_LIMIT):
            self._post(subject=f"Htmx {index}")

        response = self.client.post(
            "/fragment/contact/",
            data=json.dumps(self.payload),
            content_type="application/json",
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Too many", response.content)

    def test_throttle_honours_the_proxy_forwarded_chain(self):
        """Traefik is the peer for every visitor; buckets stay per visitor."""
        from core.abuse import CONTACT_SUBMIT_LIMIT

        proxy = "172.18.0.5"
        for index in range(CONTACT_SUBMIT_LIMIT):
            self._post(subject=f"Proxied {index}", ip=proxy, forwarded="198.51.100.7")

        blocked = self._post(subject="Proxied too many", ip=proxy, forwarded="198.51.100.7")
        self.assertEqual(blocked.status_code, 429)

        other = self._post(subject="Another visitor", ip=proxy, forwarded="198.51.100.8")
        self.assertEqual(other.status_code, 200)
        self.assertTrue(other.json()["success"])

    def test_submission_stores_the_forwarded_client_ip(self):
        from apps.content.models.contact import ContactSubmission

        self._post(ip="172.18.0.5", forwarded="198.51.100.7")
        submission = ContactSubmission.objects.get()
        self.assertEqual(str(submission.ip_address), "198.51.100.7")
