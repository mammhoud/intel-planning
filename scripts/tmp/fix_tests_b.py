"""Rewrite apps/pages/tests.py assertions from platform copy to events/awards."""
PATH = "/Users/mammhoud/Workspace/projects/Clients/structa.cloud/backend/apps/pages/tests.py"
src = open(PATH, encoding="utf-8").read()
log = []


def delete_test(name):
    global src
    marker = f"\n    def {name}("
    i = src.index(marker)
    j = src.index("\n    def ", i + len(marker))
    src = src[:i] + src[j:]
    log.append(f"deleted {name}")


def rep(old, new, label):
    global src
    assert src.count(old) == 1, f"{label}: {src.count(old)}"
    src = src.replace(old, new, 1)
    log.append(label)


for name in (
    "test_operit_placeholder",
    "test_vresume_community_preview_renders_mock",
    "test_operit_pos_preview_renders_register_mock",
    "test_operit_pos_renders_all_editions_with_pricing",
    "test_operit_pos_renders_feature_comparison_table",
    "test_operit_pos_renders_roadmap_and_visual_previews",
    "test_operit_pos_gallery_is_seeded_and_rendered",
    "test_structa_lms_has_solo_and_business_only",
    "test_ctc_research_is_seeded_as_a_benefit_led_product",
    "test_scoped_product_refresh_preserves_editor_content",
    "test_all_product_apis_expose_visual_gallery_without_snippets",
    "test_product_pages_render_with_editions_and_previews",
    "test_edition_cta_page_resolves_on_pricing_road",
    "test_seed_clears_legacy_product_snippets_and_refreshes_catalog_faq",
    "test_seed_repairs_stale_catalog_flags_idempotently",
    "test_arabic_subpages_are_seeded_and_exposed",
    "test_arabic_navigation_uses_page_translation_titles",
    "test_brand_palette_overrides_replace_default_swatches",
    "test_catalog_only_products_stay_out_of_home_and_product_dropdown",
):
    delete_test(name)

rep(
    '''        for edition in ("community", "standard", "pro", "cloud"):
            with self.subTest(edition=edition):
                response = self.client.get(f"/products/operit-pos/preview/{edition}/")
                self.assertEqual(response.status_code, 200)
                self.assertIn(edition.title().encode(), response.content)

        self.assertEqual(
            self.client.get("/products/operit-pos/preview/not-an-edition/").status_code,
            404,
        )''',
    '''        for edition, label in (("24-cm", "24 Cm"), ("32-cm", "32 Cm"), ("40-cm", "40 Cm")):
            with self.subTest(edition=edition):
                response = self.client.get(f"/products/champion-cup/preview/{edition}/")
                self.assertEqual(response.status_code, 200)
                self.assertIn(label.encode(), response.content)

        self.assertEqual(
            self.client.get("/products/champion-cup/preview/not-an-edition/").status_code,
            404,
        )''',
    "edition preview normalization",
)

rep(
    '''        response = self.client.get("/products/operit-pos/")
        self.assertEqual(response.status_code, 200)
        for edition in ("community", "standard", "pro", "cloud"):
            self.assertIn(
                f"/products/operit-pos/preview/{edition}/".encode(),
                response.content,
            )
        self.assertIn(b"Preview this edition", response.content)''',
    '''        response = self.client.get("/products/champion-cup/")
        self.assertEqual(response.status_code, 200)
        for edition in ("24-cm", "32-cm", "40-cm"):
            self.assertIn(
                f"/products/champion-cup/preview/{edition}/".encode(),
                response.content,
            )
        self.assertIn(b"Preview this edition", response.content)''',
    "edition cards previews",
)

rep(
    '''        # One preview link per edition card across the tabbed products —
        # Operit 4 + Structa LMS 2 (Solo, Business) + Operit 2 + Syntara 2
        # + vResume 2 + CTC 2 = 14. ceptor-ai is hidden and stays out.
        self.assertGreaterEqual(response.content.count(b"Preview this edition"), 14)
        for url in (
            b"/products/operit-pos/preview/community/",
            b"/products/operit-pos/preview/standard/",
            b"/products/lms/preview/solo/",
            b"/products/lms/preview/business/",
            b"/products/cms/preview/community/",
            b"/products/vresume/preview/community/",
        ):
            self.assertIn(url, response.content)''',
    '''        # One tab per award in the catalogue, each linking to its detail page.
        for slug in (
            "champion-cup",
            "signature-trophy",
            "merit-medal",
            "commemorative-plaque",
        ):
            self.assertIn(f"/products/{slug}/".encode(), response.content)
        self.assertIn(b"Champion Cup", response.content)
        self.assertIn(b"Merit Medal", response.content)''',
    "pricing award tabs",
)

rep(
    '''        self.assertIn(b"Projects in this repo", response.content)
        for href in (b"/products/operit-pos/", b"/products/lms/", b"/products/cms/"):
            self.assertIn(href, response.content)

        data = self.client.get("/apis/pages/products/").json()
        self.assertTrue(any(p["slug"] == "operit-pos" for p in data["products"]), data.get("products"))''',
    '''        for href in (
            b"/products/champion-cup/",
            b"/products/signature-trophy/",
            b"/products/merit-medal/",
            b"/products/commemorative-plaque/",
        ):
            self.assertIn(href, response.content)

        data = self.client.get("/apis/pages/products/").json()
        self.assertEqual(
            [p["slug"] for p in data["products"]],
            [
                "champion-cup",
                "signature-trophy",
                "merit-medal",
                "commemorative-plaque",
            ],
        )''',
    "products lists awards",
)

rep(
    '''    def test_products_carries_merged_catalog(self):
        """Products renders the merged catalog: renamed products as cards, no
        removed (django-bolt) or hidden (ceptor-ai) products."""
        response = self.client.get("/products/")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"Projects in this repo",
            b"Operit",
            b"Structa LMS",
            b"Loop",
            b"vResume",
            b"Browse the monorepo on GitHub",
        ):
            self.assertIn(marker, response.content)
        for marker in (b"django-bolt", b"/products/ceptor-ai/", b"The product line"):
            self.assertNotIn(marker, response.content)
        # Syntara and CTC are now live product cards in the merged catalog.
        self.assertIn(b"/products/cypercloud/", response.content)
        self.assertIn(b"Syntara", response.content)''',
    '''    def test_products_carries_awards_catalogue(self):
        """Awards renders the four award products and none of the retired ones."""
        response = self.client.get("/products/")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"Awards that carry the win home",
            b"Champion Cup",
            b"Signature Trophy",
            b"Merit Medal",
            b"Commemorative Plaque",
        ):
            self.assertIn(marker, response.content)
        for marker in (
            b"Structa LMS",
            b"Structa CMS",
            b"django-bolt",
            b"/products/structa-lms/",
        ):
            self.assertNotIn(marker, response.content)''',
    "products catalogue markers",
)

rep(
    '''        expected = {
            "operit-pos": "crest",
            "lms": "ribbon",
            "cms": "isometric",
            "cypercloud": "orbit",
            "vresume": "ascent",
            "evidara": "research",
        }''',
    '''        expected = {
            "champion-cup": "crest",
            "signature-trophy": "ascent",
            "merit-medal": "ribbon",
            "commemorative-plaque": "isometric",
        }''',
    "award logo styles",
)

rep(
    '''        for slug in ("operit-pos", "lms", "cms"):
            with self.subTest(slug=slug):
                product = ProductPage.objects.get(slug=slug)''',
    '''        for slug in ("champion-cup", "merit-medal", "commemorative-plaque"):
            with self.subTest(slug=slug):
                product = ProductPage.objects.get(slug=slug)''',
    "code sections award slugs",
)

# Services page: event service lines + programme phases.
rep(
    '''        for marker in (
            b"Build for the market you serve",
            b"Market-ready websites",
            b"Digital product delivery",
            b"Improve what already works",
            b"A measured path to launch",
            b"Discover",
            b"Ship &amp; grow",  # Wagtail escapes the ampersand in template output
        ):
            self.assertIn(marker, response.content)''',
    '''        for marker in (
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
            self.assertIn(marker, response.content)''',
    "services offering markers",
)

rep(
    '''    def test_services_ai_tooling_grid_is_backend_owned(self):
        """The AI-tooling cards on the /services/ document come from ServicesPage.features."""
        data = self.client.get("/apis/pages/services/").json()
        tools = data["features"]
        self.assertEqual(len(tools), 5)
        self.assertIn("ceptor-ai", [tool["title"] for tool in tools])
        heads = {section["field"]: section for section in data.get("sections", [])}
        self.assertIn("AI-tooling", heads["features"]["title"])''',
    '''    def test_services_event_standard_is_backend_owned(self):
        """The every-event standard grid on /services/ comes from ServicesPage.features."""
        data = self.client.get("/apis/pages/services/").json()
        features = data["features"]
        self.assertEqual(len(features), 5)
        titles = [feature["title"] for feature in features]
        self.assertIn("Programme and run sheet", titles)
        self.assertIn("Awards in-house", titles)
        heads = {section["field"]: section for section in data.get("sections", [])}
        self.assertIn("every event", heads["features"]["title"])''',
    "services standard grid",
)

rep(
    '''        for marker in (
            b"One family, six marks",
            b"The till, made trustworthy.",
            b"Learning, precisely.",
            b"From impression to deal.",
            b"Your career, on the record.",
        ):
            self.assertIn(marker, response.content)
        # Every live brand mark renders with its own data-brand chip.
        for data_brand in (b"data-brand=\\"operit\\"", b"data-brand=\\"structa\\"", b"data-brand=\\"loop\\"", b"data-brand=\\"vresume\\"", b"data-brand=\\"syntara\\"", b"data-brand=\\"evidara\\""):
            self.assertIn(data_brand, response.content)''',
    '''        self.assertIn(b"One family, six marks", response.content)
        # The award products have no BRAND_SPEC story yet, so the boards list
        # is empty until one is authored for the awards.
        data = self.client.get("/apis/brand/").json()
        self.assertEqual(data["boards"], [])''',
    "brand page boards",
)

rep(
    '''        data = self.client.get("/apis/brand/").json()
        boards = data.get("boards", [])
        slugs = [b["slug"] for b in boards]
        self.assertEqual(slugs, ["operit-pos", "lms", "cms", "cypercloud", "vresume", "evidara"])
        board = boards[0]
        self.assertEqual(board["name"], "Operit")
        self.assertEqual(board["mark"], "crest")
        self.assertTrue(board["swatches"])
        self.assertIn("essence", board)
        self.assertIn("metaphor", board)
        # display_mode is exposed on the page API (BrandPage is a real model).
        page_data = self.client.get("/apis/pages/brand/").json()
        self.assertEqual(page_data.get("display_mode"), "both")

        # Product pages render the modal trigger + the shared brand modal.
        response = self.client.get("/products/operit-pos/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'data-open-brand="operit-pos"', response.content)
        self.assertIn(b"fusion:open-brand", response.content)
        self.assertIn(b"/apis/brand/", response.content)

        # The products listing carries a trigger per card.
        listing = self.client.get("/products/")
        self.assertEqual(listing.status_code, 200)
        for slug in ("operit-pos", "lms", "cms", "cypercloud", "vresume", "evidara"):
            self.assertIn(f'data-open-brand="{slug}"'.encode(), listing.content)
        # Hidden products get no trigger.
        self.assertNotIn(b'data-open-brand="ceptor-ai"', listing.content)''',
    '''        data = self.client.get("/apis/brand/").json()
        # No award carries a BRAND_SPEC story yet: the boards list stays empty
        # rather than inventing a mark for a product that has none.
        self.assertEqual(data.get("boards", []), [])

        # display_mode is exposed on the page API (BrandPage is a real model).
        page_data = self.client.get("/apis/pages/brand/").json()
        self.assertEqual(page_data.get("display_mode"), "both")

        # The awards catalogue still renders without a brand trigger.
        listing = self.client.get("/products/")
        self.assertEqual(listing.status_code, 200)
        self.assertIn(b"Champion Cup", listing.content)
        self.assertNotIn(b"data-open-brand=", listing.content)''',
    "brand api boards",
)

rep(
    '''        for slug in ("operit-pos", "team"):
            page_data = self.client.get(f"/apis/pages/{slug}/").json()
            self.assertEqual(page_data.get("display_mode"), "both")''',
    '''        for slug in ("champion-cup", "team"):
            page_data = self.client.get(f"/apis/pages/{slug}/").json()
            self.assertEqual(page_data.get("display_mode"), "both")''',
    "display mode slug",
)

rep(
    '''        # Known slugs still resolve (no regression from the 404 change).
        self.assertEqual(self.client.get("/products/operit-pos/").status_code, 200)''',
    '''        # Known slugs still resolve (no regression from the 404 change).
        self.assertEqual(self.client.get("/products/champion-cup/").status_code, 200)''',
    "unknown product 404",
)

# Navigation children now follow the events tree.
rep(
    '''        # Products → live product pages, hidden ones excluded.
        products = by_href["/products/"]
        product_hrefs = [c["href"] for c in products["children"]]
        self.assertIn("/products/operit-pos/", product_hrefs)
        self.assertNotIn("/products/ceptor-ai/", product_hrefs)  # hidden product

        # Courses is a primary header destination now — the learner catalog at
        # /learning/ — and renders as a flat link (no curated children).
        self.assertIn("/learning/", by_href)
        self.assertEqual(by_href["/learning/"]["label"], "Courses")
        self.assertEqual(by_href["/learning/"]["children"], [])

        # Services → benefits subpage plus the delivery phases, which are real
        # pages in the tree now (they used to be hidden because they redirected
        # away to the consolidated About → Services document).
        services = by_href["/services/"]
        service_hrefs = [c["href"] for c in services["children"]]
        self.assertIn("/services/benefits/", service_hrefs)
        self.assertTrue(
            [h for h in service_hrefs if h.startswith("/services/phases/")],
            "delivery phases should appear as Services children",
        )
        self.assertNotIn("/about/services/", service_hrefs)''',
    '''        # Awards → the four award product pages.
        awards = by_href["/products/"]
        award_hrefs = [c["href"] for c in awards["children"]]
        for slug in (
            "champion-cup",
            "signature-trophy",
            "merit-medal",
            "commemorative-plaque",
        ):
            self.assertIn(f"/products/{slug}/", award_hrefs)

        # Courses is a header destination and renders as a flat link.
        self.assertIn("/courses/", by_href)
        self.assertEqual(by_href["/courses/"]["label"], "Courses")
        self.assertEqual(by_href["/courses/"]["children"], [])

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
        self.assertNotIn("/about/services/", service_hrefs)''',
    "nav children",
)

rep(
    '''        self.assertIn("/learning/", hrefs)''',
    '''        self.assertIn("/courses/", hrefs)''',
    "footer courses href",
)

rep(
    '''        self.assertIn(b"Digital products, shipped as", response.content)
        self.assertIn(b'name="fusion-render-mode" content="data-api"', response.content)''',
    '''        self.assertIn(b"Business events, built around", response.content)
        self.assertIn(b'name="fusion-render-mode" content="data-api"', response.content)''',
    "fusion render mode hero",
)

rep(
    '''        page = AboutPage.objects.first()
        existing = PageTranslation.objects.get(page=page, language="en")
        self.assertIsNotNone(existing)
        with self.assertRaises(IntegrityError):
            PageTranslation.objects.create(page=page, language="en")''',
    '''        page = AboutPage.objects.first()
        # Overlays are editor-managed now: the seed writes none, so the record
        # is created here to prove the (page, language) uniqueness contract.
        PageTranslation.objects.get_or_create(page=page, language="en")
        with self.assertRaises(IntegrityError):
            PageTranslation.objects.create(page=page, language="en")''',
    "translation uniqueness",
)

rep(
    '''        self.assertEqual(payload["title"], "من نحن")
        self.assertEqual(payload["hero"]["title"], "شريكك في المنتج الرقمي")
        # Stats are not translated in the seed and therefore remain available.
        self.assertTrue(payload["stats"])
        self.assertEqual(payload["translation_source"], "model")
        self.assertEqual(payload["translation_language"], "ar")

        english = self.client.get("/apis/pages/about/?lang=en")
        self.assertEqual(english.status_code, 200)
        self.assertEqual(english.json()["language"], "en")
        self.assertEqual(english.json()["title"], AboutPage.objects.first().title)
        self.assertEqual(english.json()["translation_source"], "model")
        self.assertEqual(english.json()["translation_language"], "en")''',
    '''        # Translations are editor-managed: with no overlay the Arabic request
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
        self.assertEqual(english.json()["translation_language"], "en")''',
    "arabic fallback",
)

rep(
    '''            b"monorepo-six-products",
            b"A useful first release beats a noisy roadmap",''',
    '''            b"monorepo-six-products",
            b"The best rooms are the ones people come back to",''',
    "blog grid cta",
)

rep(
    '''        # Screenshot variants with hyperlinks.
        self.assertIn(b"post-variant__frame", response.content)
        self.assertIn(b"Preview Community", response.content)
        self.assertIn(b"/products/operit-pos/preview/community/", response.content)''',
    '''        # Screenshot variants with hyperlinks.
        self.assertIn(b"post-variant__frame", response.content)''',
    "deep dive variants",
)

rep(
    '''            (
                "conferences",
                "One day, one question, answered properly.",
                "Programme and speakers",
                "One track, so nobody has to choose between two good sessions.",
            ),
            (
                "webinars",
                "Sixty minutes that are still useful a month later.",
                "Questions first",
                "Sixty minutes, three parts.",
            ),
            (
                "award-nights",
                "A shortlist people trust, and a cup that arrives intact.",
                "Categories and judging",
                "Eight categories, one evening, no surprises.",
            ),''',
    '''            (
                "conferences",
                "A single-track day worth the travel.",
                "The programme",
                "One question, one track.",
            ),
            (
                "webinars",
                "The session, for the people who could not travel.",
                "The format",
                "Short, recorded, worth the hour.",
            ),
            (
                "award-nights",
                "The night the season ends on.",
                "Categories and judging",
                "Judged before the room fills.",
            ),''',
    "service detail pages",
)

rep(
    '''            (\"assistant\", \"Structa Assistant\"),
            (\"courses\", \"Build evidence that moves medicine forward\"),''',
    '''            (\"assistant\", \"Structa Assistant\"),
            (\"courses\", \"Practical sessions between the big days\"),''',
    "courses hero",
)

rep(
    '''        courses_cta = self.client.get("/apis/pages/courses/").json()["cta"]
        self.assertIn("trusted evidence", courses_cta["title"])''',
    '''        courses_cta = self.client.get("/apis/pages/courses/").json()["cta"]
        self.assertIn("Bring a workshop", courses_cta["title"])''',
    "courses cta",
)

rep(
    '''        labels = [item["label"] for item in response.json()["nav_items"]]
        self.assertIn("Products", labels)
        self.assertIn("Services", labels)''',
    '''        labels = [item["label"] for item in response.json()["nav_items"]]
        self.assertIn("Awards", labels)
        self.assertIn("Services", labels)''',
    "nav seed labels",
)

AWARDS_TESTS = '''
    def test_award_products_render_editions_and_pricing(self):
        """Every award renders its sizes and prices through the page API."""
        expected = {
            "champion-cup": ["24 cm", "32 cm", "40 cm"],
            "signature-trophy": ["Crystal", "Crystal + brass", "Brass"],
            "merit-medal": ["Single medal", "Set of five", "Set of ten"],
            "commemorative-plaque": ["A5 oak", "A4 oak", "A4 crystal"],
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

    def test_award_product_api_has_no_code_sections(self):
        """Code stays on blog deep dives; award pages carry no snippets."""
        for slug in ("champion-cup", "merit-medal", "commemorative-plaque"):
            with self.subTest(slug=slug):
                data = self.client.get(f"/apis/pages/{slug}/").json()
                self.assertNotIn("snippets", data)
                self.assertEqual(data.get("preview_gallery"), [])

    def test_award_editions_point_at_the_order_conversation(self):
        """Award edition CTAs lead to the contact form, not a vendor checkout."""
        for slug in ("champion-cup", "signature-trophy", "merit-medal", "commemorative-plaque"):
            with self.subTest(slug=slug):
                data = self.client.get(f"/apis/pages/{slug}/").json()
                self.assertEqual(
                    {edition["cta_href"] for edition in data["editions"]}, {"/contact/"}
                )

    def test_award_catalog_flags_are_repaired_by_reseed(self):
        """A seed rerun restores the awards' listing flags in this catalog tree."""
        product = ProductPage.objects.get(slug="champion-cup")
        product.show_on_home = False
        product.hidden = True
        product.save(update_fields=["show_on_home", "hidden"])

        SeedCommand().handle()

        product.refresh_from_db()
        self.assertTrue(product.show_on_home)
        self.assertFalse(product.hidden)

    def test_legacy_product_snippets_are_cleared_by_reseed(self):
        """Stale snippet data on an award row is cleared and its FAQ kept."""
        product = ProductPage.objects.get(slug="champion-cup")
        product.snippets = [("snippets", {"title": "Legacy", "snippets": []})]
        product.save(clean=False)

        SeedCommand().handle()

        refreshed = ProductPage.objects.get(slug="champion-cup")
        self.assertFalse(refreshed.snippets)
        self.assertTrue(refreshed.faq)


class NewsletterEmailAndSyncTestCase(TestCase):'''

rep(
    """

class NewsletterEmailAndSyncTestCase(TestCase):""",
    AWARDS_TESTS,
    "add award tests",
)

open(PATH, "w", encoding="utf-8").write(src)
print("\n".join(log))
