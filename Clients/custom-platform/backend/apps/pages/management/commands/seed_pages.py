"""
Seed the Wagtail page tree with the events and awards content.

Creates the site record plus Home / About / Services / Awards / Blog /
Pricing / Contact / FAQ / Privacy pages. The editor-restored pages (home,
about, the awards catalogue published at /products/, and the FAQ) read their
content from ``apps/pages/seed_data/events_content.json`` so a re-seed
reproduces the events site instead of the retired platform copy.

Idempotent: pages already present under the site root are left untouched;
empty content fields added by later migrations are backfilled.

Usage:
    python manage.py seed_pages
"""
import json
import logging
import os
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from wagtail.contrib.redirects.models import Redirect
from wagtail.models import Locale, Page, Site

logger = logging.getLogger(__name__)

from apps.content.models.translations import PageTranslation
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
    PhasePage,
    PricingPage,
    PrivacyPage,
    ProductPage,
    ProductsPage,
    PromptPage,
    ServicesPage,
    ShopPage,
    StartupPage,
    TeamPage,
)

# Bilingual overlays are deliberately partial: untranslated fields continue to
# use the canonical Wagtail content through the API fallback contract. The
# Home page carries the first authored Arabic overlay (hero + CTA keys only) so
# the editor-managed translation layer ships with real, reviewable content on
# day one — the remaining pages fall back to English until an editor adds more.
DEFAULT_PAGE_TRANSLATIONS: dict = {
    "home": {
        "ar": {
            "title": "الرئيسية",
            "search_description": "فعاليات أعمال تُبنى حول الناس: مؤتمرات وندوات وليالي جوائز، وأدوات نُشغّل بها فعالياتنا.",
            "content": {
                "hero": {
                    "badge": "custom-platform · فعاليات الأعمال",
                    "title": "فعاليات أعمال تُبنى حول",
                    "accent": "الناس",
                    "subtitle": "نُدير المؤتمرات والندوات وليالي الجوائز لفرق في الخليج والشام وشمال أفريقيا — وننشر المقالات التي تُبقي الحوار مستمرًا بينها.",
                    "primary_cta": {
                        "label": "شاهد الجلسات القادمة",
                        "href": "/webinars/",
                        "style": "secondary",
                    },
                    "secondary_cta": {
                        "label": "اقرأ المقالات",
                        "href": "/blog/",
                        "style": "white",
                    },
                    "trusted_by": "مؤتمرات · ندوات · جوائز · مقالات",
                },
                "cta": {
                    "title": "أفضل القاعات هي التي يعود الناس إليها",
                    "subtitle": "نُخطّط للبرنامج، ونُدير اليوم، ونُسلّم الجوائز، ونكتب ما قيل — حتى يستمر أثر العمل بعد إغلاق الأبواب.",
                    "primary_cta": {
                        "label": "استعرض مكتبة الندوات",
                        "href": "/webinars/",
                        "style": "white",
                    },
                    "secondary_cta": {
                        "label": "اقرأ المقالات",
                        "href": "/blog/",
                        "style": "outline",
                    },
                },
            },
        },
    },
}
# Overlays are editor-managed: an empty payload for a page means the canonical
# English content serves that language through the fallback contract.

DEFAULT_SITE_LANGUAGES = [
    {"code": "en", "name": "English", "native_name": "English", "direction": "ltr", "flag": "🇬🇧", "is_active": True, "sort_order": 0},
    {"code": "ar", "name": "Arabic", "native_name": "العربية", "direction": "rtl", "flag": "🇸🇦", "is_active": True, "sort_order": 10},
    {"code": "sv", "name": "Swedish", "native_name": "Svenska", "direction": "ltr", "flag": "🇸🇪", "is_active": True, "sort_order": 20},
    {"code": "fr", "name": "French", "native_name": "Français", "direction": "ltr", "flag": "🇫🇷", "is_active": True, "sort_order": 30},
    {"code": "de", "name": "German", "native_name": "Deutsch", "direction": "ltr", "flag": "🇩🇪", "is_active": True, "sort_order": 40},
    {"code": "es", "name": "Spanish", "native_name": "Español", "direction": "ltr", "flag": "🇪🇸", "is_active": True, "sort_order": 50},
    {"code": "pt", "name": "Portuguese", "native_name": "Português", "direction": "ltr", "flag": "🇧🇷", "is_active": True, "sort_order": 60},
]

# Services the project offers — the “feature” grid on the Services page.
# Three service lines: website building, product & project development, and
# enhancements — mirrors the frontend services page (cards + deliverables).
DEFAULT_SERVICES_SECTIONS = {
    "services": [
        (
            "services",
            {
                "title": "Three ways to put on the day",
                "description": (
                    "Run a full conference, a recorded webinar or an award night \u2014 "
                    "or hand us the season and let the calendar do the planning."
                ),
                "services": [
                    {
                        "icon": "M4 5h16v14H4z M4 12h16",
                        "title": "Conferences",
                        "description": "A single-track day with curated speakers, programmed breaks and a written record afterwards.",
                        "deliverables": ["Programme and run sheet", "Speaker curation and briefing", "Venue, registration and catering", "Notes and recordings"],
                        "cta_label": "See conferences",
                        "cta_href": "/conferences/",
                    },
                    {
                        "icon": "M13 10V3L4 14h7v7l9-11h-7z",
                        "title": "Webinars",
                        "description": "One question, one hour, recorded and edited \u2014 for the people who could not travel.",
                        "deliverables": ["Session format and host", "Registration and reminders", "Recording and edit", "Written notes"],
                        "cta_label": "See webinars",
                        "cta_href": "/webinars/",
                    },
                    {
                        "icon": "M12 2l8 4v6c0 5-3.5 8-8 10-4.5-2-8-5-8-10V6l8-4z",
                        "title": "Award nights",
                        "description": "Categories, judging, a public shortlist and the night itself \u2014 with the cups and medals produced in-house.",
                        "deliverables": ["Categories and judging", "Public shortlist", "Cups, medals and plaques", "Hosting on the night"],
                        "cta_label": "See award nights",
                        "cta_href": "/award-nights/",
                    },
                ],
            },
        )
    ],
    "process": [
        (
            "process",
            {
                "title": "How an event runs",
                "description": (
                    "Four phases, each ending in something you can hold: a brief, a "
                    "programme, the day itself, and the record afterwards."
                ),
                "steps": [
                    {
                        "title": "Brief",
                        "description": "We agree the question the day answers, who should be in the room, and how the event is judged a success.",
                        "deliverable": "Written brief and budget",
                    },
                    {
                        "title": "Programme",
                        "description": "We curate the speakers, build the run sheet and brief every session lead on the question they answer.",
                        "deliverable": "Programme and run sheet",
                    },
                    {
                        "title": "Host",
                        "description": "We run the room: registration, timing, questions, and the awards themselves.",
                        "deliverable": "The day, delivered",
                    },
                    {
                        "title": "Publish",
                        "description": "Notes, recordings, the shortlist and the winners go out within two working days.",
                        "deliverable": "Notes, recordings and article",
                    },
                ],
            },
        )
    ],
}


# Service detail pages \u2014 one FeaturesPage per event service line. The event
# routes (/conferences/, /webinars/, /award-nights/) render hero + cards +
# checklist + CTA from /apis/pages/<slug>/ instead of hardcoded copy.
# ``features`` holds the capability cards; ``body`` holds the lower section as
# semantic HTML rendered by the shared ``.service-body`` styles.
#
# Slugs retired with the platform-era services: the seed deletes these pages
# and leaves a permanent redirect to /services/ (see RETIRED_SERVICE_SLUGS).
DEFAULT_SERVICE_DETAIL_PAGES = [
    {
        "title": "Conferences",
        "slug": "conferences",
        "seo_title": "Business conferences across the Gulf, Levant and North Africa",
        "search_description": "Single-track business conferences: curated speakers, programmed breaks, notes and recordings published within two working days.",
        "hero": [
            (
                "hero",
                {
                    "badge": "service \u00b7 conferences",
                    "title": "A single-track day worth the travel.",
                    "subtitle": "Curated speakers, programmed breaks and a written record afterwards \u2014 a conference built around one question rather than three parallel tracks.",
                    "primary_cta": {"label": "See upcoming sessions", "href": "/webinars/", "style": "primary"},
                    "secondary_cta": {"label": "Talk about your event", "href": "/contact/", "style": "secondary"},
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "What we run",
                    "features": [
                        {"icon": "programme", "title": "The programme", "description": "Speakers who run the businesses they describe, briefed on the question the day answers."},
                        {"icon": "room", "title": "The room", "description": "Venue, seating, registration and catering planned so the right people meet on purpose."},
                        {"icon": "record", "title": "The record", "description": "Notes, recordings and one article published within two working days of the doors closing."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Bring us a question worth a room",
                    "subtitle": "Tell us the decision your team is facing and we will tell you whether a conference is the right way to answer it.",
                    "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "secondary_cta": {"label": "See upcoming sessions", "href": "/webinars/", "style": "outline"},
                },
            )
        ],
        "body": (
            "<p class=\"tag-marker\">the format</p>"
            "<h2>One question, one track.</h2>"
            "<ul>"
            "<li>Every session answers the question the conference was built around.</li>"
            "<li>Roundtables and breaks are programmed, not left to chance.</li>"
            "<li>Arabic and English programmes, slides and notes are produced together.</li>"
            "<li>Notes and recordings go out within two working days.</li>"
            "</ul>"
            "<p>Dates, venues and remaining seats are listed in the <a href=\"/webinars/\">webinar library</a>.</p>"
        ),
    },
    {
        "title": "Webinars",
        "slug": "webinars",
        "seo_title": "Webinar library \u2014 live and recorded sessions | Custom Platforms",
        "search_description": "Live webinars and their replays on the stack this site runs on: the catalogue, the CMS, the checkout and the deployment behind a real launch. Browse by level and length.",
        "hero": [
            (
                "hero",
                {
                    "badge": "webinars \u00b7 live and on-demand",
                    "title": "The webinar library",
                    "subtitle": "Live sessions and their replays on the stack this site runs on \u2014 one question, one host, and the recording afterwards. Browse by level and length, or take the next session on the calendar.",
                    "primary_cta": {"label": "Browse the library", "href": "#catalog", "style": "primary"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "secondary"},
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "How a session runs",
                    "features": [
                        {"icon": "format", "title": "The format", "description": "One question, two speakers and a host who keeps the hour to time."},
                        {"icon": "register", "title": "The audience", "description": "Registration, reminders and the join link handled for you; free to register."},
                        {"icon": "record", "title": "The recording", "description": "Edited and published with the notes, so the session outlives the hour."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Bring a webinar to your team",
                    "subtitle": "Sessions run live for your team, in Arabic or English, recorded and written up afterwards \u2014 one hour, one question.",
                    "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "secondary_cta": {"label": "Browse the library", "href": "#catalog", "style": "outline"},
                },
            )
        ],
        "body": (
            "<p class=\"tag-marker\">the format</p>"
            "<h2>One hour, recorded, worth the time.</h2>"
            "<ul>"
            "<li>Free to register, with the join link and reminders sent automatically.</li>"
            "<li>Questions are collected during the session and answered before the close.</li>"
            "<li>The recording is edited and published with the notes.</li>"
            "</ul>"
            "<p>The library above lists every session: live ones first, then the replays.</p>"
        ),
    },
    {
        "title": "Award nights",
        "slug": "award-nights",
        "seo_title": "Award nights: categories, judging and the awards themselves",
        "search_description": "Award nights run end to end: categories, judging, a public shortlist, and the trophies, medals and plaques produced in-house.",
        "hero": [
            (
                "hero",
                {
                    "badge": "service \u00b7 award nights",
                    "title": "The night the season ends on.",
                    "subtitle": "Categories, judging, a public shortlist and the night itself \u2014 with the trophies, medals and plaques produced in-house and delivered before the doors open.",
                    "primary_cta": {"label": "See the tools", "href": "/products/", "style": "primary"},
                    "secondary_cta": {"label": "Talk about an award night", "href": "/contact/", "style": "secondary"},
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "What the night includes",
                    "features": [
                        {"icon": "judging", "title": "Categories and judging", "description": "Categories written before entries open, with judges briefed and scoring agreed in advance."},
                        {"icon": "shortlist", "title": "The shortlist", "description": "Shortlisted entries are announced publicly ahead of the night, with the criteria attached."},
                        {"icon": "awards", "title": "The awards", "description": "The trophies, medals and plaques we make for the night \u2014 engraved, boxed and delivered before the doors open."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Run your award night with us",
                    "subtitle": "Bring the categories and the entries; we bring the judging, the room and the awards.",
                    "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "secondary_cta": {"label": "See the tools", "href": "/products/", "style": "outline"},
                },
            )
        ],
        "body": (
            "<p class=\"tag-marker\">the night</p>"
            "<h2>Judged before the room fills.</h2>"
            "<ul>"
            "<li>Eight categories judged in advance and shortlisted publicly.</li>"
            "<li>Winners receive the headline trophy; the shortlist receives a medal.</li>"
            "<li>Hosts and sponsors receive a commemorative plaque with their name and the event mark.</li>"
            "<li>Awards are engraved, boxed and delivered the week before.</li>"
            "</ul>"
            "<p>The tools we run it on are on the <a href=\"/products/\">catalogue page</a>.</p>"
        ),
    },
]


# Service documents the event service lines replaced. The seed retires them
# from the tree and leaves a permanent redirect to /services/ (see the
# retirement loop in ``handle()``).
RETIRED_SERVICE_SLUGS = (
    "software-engineering",
    "ai-agents",
    "cloud-engineering",
    "cost-optimization",
    "monitoring",
)


DEFAULT_ASSISTANT_PAGE = {
    "title": "Custom Platforms Assistant",
    "slug": "assistant",
    "seo_title": "Custom Platforms Assistant",
    "search_description": "Ask the Custom Platforms assistant for help with courses, content, and learning.",
    "hero": [
        (
            "hero",
            {
                "badge": "assistant",
                "title": "Custom Platforms Assistant",
                "subtitle": "Ask about courses, content, or anything else on the platform. Replies stream live from the Custom Platforms assistant.",
            },
        )
    ],
}

# The standard every event ships with \u2014 the feature grid on /services/.
DEFAULT_SERVICES_STANDARD = {
    "features": [
        (
            "features",
            {
                "eyebrow": "the standard \u00b7 every event",
                "title": "What every event ships with, whichever format you pick.",
                "description": "The parts that make the day worth repeating, included rather than quoted as extras.",
                "features": [
                    {"icon": "programme", "title": "Programme and run sheet", "description": "A timed programme with speaker briefs, so nobody has to improvise the day."},
                    {"icon": "bilingual", "title": "Arabic and English", "description": "Programmes, slides and notes produced together \u2014 not translated afterwards."},
                    {"icon": "record", "title": "Notes and recordings", "description": "Published within two working days, so the argument survives past the room."},
                    {"icon": "awards", "title": "Awards in-house", "description": "Cups, medals and plaques engraved and boxed by the same team that runs the night."},
                    {"icon": "photo", "title": "Photography", "description": "Stage, winners and the room, delivered with the notes for press and sponsors."},
                ],
            },
        )
    ],
}

# Blog posts \u2014 the \u201cInsights\u201d grid on the Blog page (mirrors the repo's 18-post
# count loosely; the grid is editor-driven so more posts can be added anytime).
# Each post ALSO becomes a BlogPostPage child (see handle()) so grid cards link
# to live /blog/<slug>/ detail pages \u2014 slugs here must match those pages.
# Card fields rendered by BlogPostBlock on the Blog index. Post dicts may
# also carry BlogPostPage-only model fields (seo_title, search_description,
# hero_screenshot_url) that must not leak into the StreamField struct.
BLOG_POST_BLOCK_FIELDS = {"title", "slug", "page", "category", "date", "read_time", "excerpt"}


DEFAULT_BLOG_POSTS = [
    {
        "title": "A fast first visit is a product decision",
        "slug": "why-landing-pages-as-documents",
        "category": "Product",
        "date": "2026-07-28",
        "read_time": "6 min read",
        "excerpt": "Performance is part of trust. A clear page that arrives quickly gives customers more confidence before the first conversation.",
    },
    {
        "title": "Designing bilingual journeys without duplication",
        "slug": "htmx-fragments-vs-json-apis",
        "category": "Content",
        "date": "2026-07-14",
        "read_time": "5 min read",
        "excerpt": "A practical way to keep Arabic and English content aligned while letting each language sound natural.",
    },
    {
        "title": "Give content teams a useful control room",
        "slug": "wagtail-streamfield-marketing",
        "category": "Operations",
        "date": "2026-06-30",
        "read_time": "8 min read",
        "excerpt": "Good editorial structure helps marketing teams move quickly without turning every page into a design negotiation.",
    },
    {
        "title": "Small interactions, better focus",
        "slug": "alpine-reactivity-landing",
        "category": "Experience",
        "date": "2026-06-12",
        "read_time": "4 min read",
        "excerpt": "Use interaction where it clarifies a decision, not where it adds noise to a page that should simply help someone move forward.",
    },
    {
        "title": "Build a system your team can inherit",
        "slug": "monorepo-six-products",
        "category": "Delivery",
        "date": "2026-05-20",
        "read_time": "7 min read",
        "excerpt": "The best platform handoff is not a technical monument. It is a set of understandable decisions that people can safely extend.",
    },
    {
        "title": "A practical performance budget for launch",
        "slug": "server-time-streamed-htmx",
        "category": "Performance",
        "date": "2026-05-04",
        "read_time": "3 min read",
        "excerpt": "Reserve space for the content that matters, keep the critical path small, and measure the experience on real regional networks.",
    },
    {
        "title": "When content becomes a product surface",
        "slug": "advanced-content-architecture",
        "category": "Architecture",
        "date": "2026-08-09",
        "read_time": "10 min read",
        "seo_title": "Advanced content architecture | Custom Platforms",
        "search_description": "Learn how structured content connects editorial intent, localization, performance, and safe change across product pages.",
        "excerpt": "Advanced content architecture is more than a flexible editor: it is the system that connects intent, localization, rendering, performance, and safe change.",
    },
    {
        "title": "A self-contained HTML component, rendered safely",
        "slug": "html-component-render-preview",
        "category": "Engineering",
        "date": "2026-08-09",
        "read_time": "8 min read",
        "seo_title": "Safe HTML render previews | Custom Platforms",
        "search_description": "See how a self-contained HTML component can stay copyable as source while rendering safely in a sandboxed blog preview.",
        "excerpt": "A practical sample showing how an editor-authored HTML component can stay readable as code and become a safe, clickable preview on the blog.",
    },
    # Engineering deep dives — implementation code is intentionally hosted
    # only by BlogPostPage records. Product pages stay focused on outcomes,
    # editions, and visual previews.
    {
        "title": "Modelling a course catalogue in Wagtail",
        "slug": "formint-pos-data-model",
        "category": "Engineering",
        "date": "2026-07-06",
        "read_time": "9 min read",
        "excerpt": "The SQLite schema, Rust models and Tauri commands behind Operit POS — moved here from the product page so each code section lives with its story.",
    },
    {
        "title": "The Custom Platforms LMS content model",
        "slug": "structa-lms-content-model",
        "category": "Engineering",
        "date": "2026-06-22",
        "read_time": "7 min read",
        "excerpt": "How Custom Platforms LMS models courses and enrollments in Wagtail + django-fusion — the content-driven pattern the Loop site builder generalizes.",
    },
    {
        "title": "The Operit block library",
        "slug": "operit-block-library",
        "category": "Engineering",
        "date": "2026-06-08",
        "read_time": "6 min read",
        "excerpt": "The StreamField blocks and server-rendered fragments that make a site content-driven — the code behind every custom-platform page.",
    },
]


DEFAULT_BLOG_SECTION = {
    "blog": [
        (
            "blog",
            {
                "title": "Ideas for the next release",
                "description": (
                    "Practical notes on launching digital services, keeping first visits fast, "
                    "and giving content teams control after handover."
                ),
                # BlogPostBlock only defines card fields (title, slug, page,
                # category, date, read_time, excerpt). The post dicts also
                # carry BlogPostPage model fields (seo_title, search_description,
                # hero_screenshot_url), so filter to the block's schema here —
                # the model path below reads the full dicts directly.
                "posts": [
                    {k: v for k, v in post.items() if k in BLOG_POST_BLOCK_FIELDS}
                    for post in DEFAULT_BLOG_POSTS
                ],
            },
        )
    ],
}


# Full body content for each seeded post — rendered on the /blog/<slug>/
# detail pages (BlogPostPage children of the Blog index). Keys match the
# ``slug`` values in DEFAULT_BLOG_SECTION so grid cards link to live pages.
DEFAULT_BLOG_POST_BODIES = {
    "why-landing-pages-as-documents": (
        "<p>When we rebuilt the custom-platform landing pages, the first "
        "decision was the rendering model. The old stack shipped a heavy "
        "React SPA: a shell, a hydration step, and a JSON API feeding it. "
        "The browser waited through all three before a user saw text.</p>"
        "<h2>The document model</h2>"
        "<p>We switched to the AHA stack — Astro, HTMX, Alpine. Every page is "
        "finished HTML in one response. The server composes the document from "
        "Wagtail StreamField blocks; the browser just paints it.</p>"
        "<p>The difference is measurable: first paint dropped from seconds to "
        "tens of milliseconds, and SEO tools stopped complaining about empty "
        "shells. A page is a document again, not an application bootstrap.</p>"
        "<h2>What we kept</h2>"
        "<ul><li>HTMX fragments for the rare dynamic region</li>"
        "<li>Alpine.js for micro-interactions — accordions, toggles, counters</li>"
        "<li>Wagtail as the single source of content truth</li></ul>"
        "<p>No SPA shell, no hydration waterfall — just the web as it should "
        "be.</p>"
    ),
    "htmx-fragments-vs-json-apis": (
        "<p>Every interactive region on a marketing site is a trade: fetch "
        "JSON and render it client-side, or fetch HTML and let the server do "
        "the rendering. HTMX picks the second, and it is the right default "
        "for content sites.</p>"
        "<h2>The API contract tax</h2>"
        "<p>JSON APIs force you to maintain a schema, a serializer, and a "
        "client-side renderer that all agree. Add a field and you touch three "
        "files. Streaming HTML removes the decoder entirely — the response is "
        "the UI.</p>"
        "<h2>Where it shines</h2>"
        "<p>Our contact form, newsletter subscribe, and server-time demo all "
        "swap small HTML fragments into place. The Django view returns a "
        "finished fragment; HTMX does the swap. There is no frontend state to "
        "desync.</p>"
        "<p>Half the frontend state we used to maintain simply no longer "
        "exists.</p>"
    ),
    "wagtail-streamfield-marketing": (
        "<p>Marketing sites live and die by iteration speed. A page builder "
        "gives editors speed but fights developers; hand-rolled templates give "
        "developers control but bottleneck editors. StreamField sits in the "
        "middle.</p>"
        "<h2>Sections, not pages</h2>"
        "<p>Each section of a landing page is a StructBlock with its own "
        "Django template. Editors compose and reorder sections; developers own "
        "the templates. Nobody needs a drag-drop page builder.</p>"
        "<p>The result is composition superpowers without the complexity: "
        "hero, stats, features, testimonials, pricing, FAQ — each a block, "
        "each rendered server-side, each editable in the Wagtail admin.</p>"
        "<h2>Why it scales</h2>"
        "<p>Blocks are plain Python classes with plain Django templates. New "
        "sections ship in a day, and the API serializer and server renderer "
        "pick them up automatically from the same field list.</p>"
        "<h2>Real StreamField blocks from Loop</h2>"
        "<p>A Hero block — the simplest section that starts every page document:</p>"
        "<pre><code>from wagtail import blocks\n\nclass HeroBlock(blocks.StructBlock):\n    badge = blocks.CharBlock(max_length=80, required=False)\n    title = blocks.CharBlock(max_length=200)\n    accent = blocks.CharBlock(max_length=60, required=False)\n    subtitle = blocks.TextBlock(required=False)\n    primary_cta = ButtonBlock(required=False)\n    secondary_cta = ButtonBlock(required=False)\n\n    class Meta:\n        template = 'content/blocks/hero.html'\n        label = 'Hero'\n</code></pre>"
        "<p>A course page — content-driven with a curriculum StreamField:</p>"
        "<pre><code>class CoursePage(Page):\n    title = models.CharField(max_length=255)\n    description = RichTextField(blank=True)\n    price_cents = models.IntegerField(default=0)\n    curriculum = StreamField([\n        ('lesson', LessonBlock()),\n        ('quiz', QuizBlock()),\n    ], use_json_field=True)\n\n    content_panels = Page.content_panels + [\n        FieldPanel('description'),\n        FieldPanel('price_cents'),\n        FieldPanel('curriculum'),\n    ]\n</code></pre>"
        "<p>These blocks ship from one codebase and render on both Django and Astro — the API auto-exposes every field from the same block list.</p>"
    ),
    "alpine-reactivity-landing": (
        "<p>Landing pages need a little reactivity — an accordion, a theme "
        "toggle, a count-up on scroll. They do not need a framework's "
        "reconciliation engine.</p>"
        "<h2>A few x-data attributes</h2>"
        "<p>Alpine.js adds declarative behavior with plain HTML attributes. "
        "Our FAQ accordion is an <code>x-data</code> directive and a couple "
        "of <code>x-show</code> toggles. The contact modal is the same shape. "
        "There is no component tree to mount.</p>"
        "<h2>The AHA promise</h2>"
        "<p>Astro renders the document, HTMX swaps fragments, Alpine hydrates "
        "micro-interactions. Each tool does one job and stays out of the "
        "critical path. Accordions, toggles, counters — a few x-data "
        "attributes instead of a framework.</p>"
    ),
    "monorepo-six-products": (
        "<p>Six projects, one repository, one CI pipeline. The custom-platform "
        "monorepo holds Django sites, an Astro frontend, a desktop POS, and "
        "the libraries that bind them.</p>"
        "<h2>Shared everything</h2>"
        "<p>Configs, assets, and component templates live once under "
        "<code>projects/</code>. Sites pick from them instead of copying. A "
        "fix in django-fusion propagates to every site in one commit.</p>"
        "<h2>The cost</h2>"
        "<p>Monorepos trade isolation for consistency. We pay it down with a "
        "strict Makefile dispatcher and per-site tests, so a change to shared "
        "code is validated against every consumer before it lands.</p>"
        "<p>For a small team shipping products that share a stack, the "
        "trade is worth it.</p>"
        "<h2>Operit POS: the SQLite schema shared across editions</h2>"
        "<p>Every Operit POS edition starts from the same local schema. Community "
        "uses it directly, Standard adds a sync layer, and Pro turns it into "
        "a cloud master. Here is the core of it:</p>"
        "<pre><code>CREATE TABLE sales (\n  id INTEGER PRIMARY KEY AUTOINCREMENT,\n  terminal_id TEXT NOT NULL,\n  total_cents INTEGER NOT NULL,\n  payment_method TEXT NOT NULL,\n  created_at TEXT NOT NULL DEFAULT (datetime('now'))\n);\n\nCREATE TABLE sale_items (\n  id INTEGER PRIMARY KEY AUTOINCREMENT,\n  sale_id INTEGER NOT NULL REFERENCES sales(id),\n  product_id TEXT NOT NULL,\n  quantity INTEGER NOT NULL,\n  unit_cents INTEGER NOT NULL\n);\n</code></pre>"
        "<p>The Rust model that maps to this schema via Diesel ORM:</p>"
        "<pre><code>#[derive(Queryable, Insertable, Serialize)]\n#[diesel(table_name = crate::db::schema::sales)]\npub struct Sale {\n    pub id: i32,\n    pub terminal_id: String,\n    pub total_cents: i32,\n    pub payment_method: String,\n    pub created_at: String,\n}\n</code></pre>"
        "<p>The Tauri command that generates an invoice — reusable across Standard and Pro:</p>"
        "<pre><code>#[tauri::command]\npub fn generate_invoice(sale_id: i32, state: State<AppState>) -> Result<String, String> {\n    let conn = &mut state.pool.get().map_err(|e| e.to_string())?;\n    let sale: Sale = sales::table.find(sale_id).first(conn).map_err(|e| e.to_string())?;\n    let items: Vec<SaleItem> = sale_items::table\n        .filter(sale_items::sale_id.eq(sale_id)).load(conn).map_err(|e| e.to_string())?;\n    render_invoice_pdf(&sale, &items)\n}\n</code></pre>"
        "<p>One codebase, four editions — the schema and commands stay the same, "
        "and each edition gates features on top of them.</p>"
    ),
    "server-time-streamed-htmx": (
        "<p>The smallest useful fragment endpoint proves the whole pipeline: "
        "a button, an HTMX attribute, and a Django view that returns the "
        "server time as an HTML fragment.</p>"
        "<h2>The endpoint</h2>"
        "<p><code>/fragment/ping/</code> renders the current timestamp into a "
        "small <code>div</code>. A request with the <code>HX-Request</code> "
        "header swaps it into the page — no JSON, no re-render of the "
        "document, no client state.</p>"
        "<pre><code>from django.http import HttpResponse\nfrom django.utils import timezone\n\ndef server_time(request):\n    now = timezone.now().isoformat()\n    if request.headers.get('HX-Request'):\n        return HttpResponse(f'<div id=\"server-time\">{now}</div>')\n    return HttpResponse(f'<p>Server time: {now}</p>')\n</code></pre>"
        "<h2>Why it matters</h2>"
        "<p>If a five-line fragment endpoint works end to end, the heavier "
        "regions — contact forms, newsletter signup, product filters — ride "
        "the same rails. The demo is trivial; the architecture it proves is "
        "not.</p>"
    ),
    "html-component-render-preview": (
        "<p>A good HTML sample should do two jobs at once: teach the structure and let a reader see the result. The blog now keeps those jobs together. The code remains copyable, while the Render preview control opens the same document in a sandboxed frame.</p>"
        "<h2>One document, two readings</h2>"
        "<p>The example below is intentionally self-contained. It has no external stylesheet, no JavaScript, and no dependency on the landing page runtime. That makes it useful as a reference and predictable when it is opened as a preview.</p>"
        "<p>On the product pages we keep the surface calm and link to deep dives like this one. On the blog, advanced readers get the full implementation context without forcing every first visit through a code wall.</p>"
        "<h2>Why the preview is sandboxed</h2>"
        "<p>Previewing editor-authored markup is an enhancement, not permission to execute arbitrary page code. The preview frame uses a sandbox without script permissions, so the sample can demonstrate semantic HTML and inline CSS while scripts remain inert.</p>"
        "<p>That small boundary is the useful pattern: code is visible, the result is tangible, and the host document keeps control of its own runtime.</p>"
        "<p>Next, read the <a href=\"/blog/advanced-content-architecture/\">content architecture guide</a> for the editorial boundary, or <a href=\"/products/\">inspect a visual product surface</a> without leaving the post journey.</p>"
    ),
    "formint-pos-data-model": (
        "<p>Operit POS keeps its point-of-sale core deliberately small: one "
        "SQLite database, a handful of Rust models, and Tauri commands that "
        "read and write them. This post is the code that used to sit on the "
        "product page — moved here so it can be read, discussed and copied "
        "with the story attached.</p>"
        "<h2>The schema</h2>"
        "<p>Everything starts from two tables: a sale and its line items. "
        "Money is stored in cents (never floats), the terminal id scopes the "
        "row, and the timestamp is generated by SQLite itself.</p>"
        "<h2>The model</h2>"
        "<p>The Rust side is a Diesel <code>Queryable</code> mirror of the "
        "schema — one field per column, typed, serializable for the frontend. "
        "The invoice command shows the pattern end to end: borrow a connection "
        "from the pool, load the sale and its items, render the PDF.</p>"
        "<p>The full code is below. Copy the patterns — not the database — "
        "into your own project.</p>"
    ),
    "structa-lms-content-model": (
        "<p>The learning platform models content the way the CMS does: "
        "Wagtail pages plus StreamField blocks. A course is a page with a "
        "curriculum; an enrollment is a fusion viewset over that content.</p>"
        "<h2>Why pages, not tables</h2>"
        "<p>Courses are content — editors should compose lessons and quizzes "
        "without a migration. StreamField gives them exactly that, and the "
        "frontend consumes the same structure the CMS does.</p>"
        "<h2>The viewset</h2>"
        "<p>Reads ride django-fusion's <code>ModelViewset</code>: a class, a "
        "model and a field list. The enrollment row tracks progress and the "
        "completion date; everything else is derived from it.</p>"
    ),
    "operit-block-library": (
        "<p>Every custom-platform page is composed from the blocks in this post. "
        "A section is a StructBlock with a Django template; the page is a "
        "StreamField of those sections; the server renders finished HTML.</p>"
        "<h2>The hero block</h2>"
        "<p>One block, one template. The editor picks a badge, a title, a "
        "subtitle and optional CTAs — no design system negotiation, no custom "
        "page builder.</p>"
        "<h2>The fragment</h2>"
        "<p>The template is deliberately plain: a section, a heading, a "
        "paragraph. It is what HTMX swaps when a fragment request comes in — "
        "the same road as the full page, so the two can never drift.</p>"
    ),
    "advanced-content-architecture": (
        "<p>Advanced content architecture starts with a change in perspective: a landing page is not a pile of marketing sections. It is a product surface with a contract connecting what the team wants to say, what the customer needs to understand, and what the system can safely deliver across languages, devices, and render paths.</p>"
        "<h2>Model intent before appearance</h2>"
        "<p>A durable content model names the job of a section before it names its visual treatment. A hero establishes context and a next action. A comparison makes a trade-off legible. Proof reduces doubt. A related post gives a curious reader a deeper route. When these responsibilities are explicit, editors can compose pages without turning every revision into a design or engineering request.</p>"
        "<p>This is why structured blocks are more useful than a generic rich-text field for a product surface. Each block becomes a small editorial API: it has a purpose, required information, validation rules, and a known rendering contract.</p>"
        "<h2>Separate the document from the deep dive</h2>"
        "<p>A product page should answer the buyer's immediate questions: what the product does, who it is for, what each edition includes, and what the next step costs. Long implementation detail belongs in a related engineering article. This separation keeps the product page calm and fast while giving advanced readers proper narrative, context, and a comment thread.</p>"
        "<p>A reference card can point to a deep dive without reproducing its implementation. The catalog remains readable, and the engineering story stays searchable and linkable on its own terms.</p>"
        "<p>For a practical starting point, compare the <a href=\"/blog/wagtail-streamfield-marketing/\">StreamField editorial model</a> with the <a href=\"/blog/htmx-fragments-vs-json-apis/\">server-rendered API contract</a>. The two patterns make the boundary between content ownership and interface delivery concrete.</p>"
        "<h2>Make localization a content concern</h2>"
        "<p>Localization should not be a late translation layer placed on top of finished markup. The content contract needs to tolerate different sentence lengths, reading directions, and examples from the beginning. Keep headings independent from accents, allow partial Arabic overlays without blanking canonical content, and test the same section sequence in every supported language.</p>"
        "<p>The goal is not identical words. It is equivalent intent: a natural Arabic headline may have a different rhythm from its English partner, but it should still lead to the same decision and carry the same meaning.</p>"
        "<h2>Use one content contract across render roads</h2>"
        "<p>When a system has a Django render path and an Astro data path, drift is the hidden tax. One road gains a field, another forgets a link, and the editor sees two versions of the same page. Make the page model the source of truth, expose predictable serialized shapes, and let both roads consume the same sections.</p>"
        "<p>For dynamic moments, server-rendered fragments keep the contract close to the content owner. A form response, filtered list, or comment card arrives as a finished accessible fragment. The client enhances the document instead of rebuilding it from a second model.</p>"
        "<h2>Design for safe change</h2>"
        "<p>Advanced architecture is ultimately a change-management practice. Every field should have an owner, every page type should have a publishing boundary, and every compatibility decision should be visible in tests. Keep old stored data readable while removing its public presentation. Add a migration when the data contract truly changes, a redirect when a URL changes, and a focused test when a section moves.</p>"
        "<p>The result is a system that can become more ambitious without becoming more fragile: a quiet product page for the first visit, a detailed blog for the second read, and a content model that lets the team own both.</p>"
        "<p>Ready to apply the pattern? <a href=\"/services/benefits/\">Review the shared stack</a>, then <a href=\"/contact/\">start a conversation</a> about the smallest useful surface for your team.</p>"
    ),
}


# Code sections are authored only on BlogPostPage deep dives. Product pages
# do not seed or link code blocks; their public contract is visual previews and
# edition information. Keys match the deep-dive slugs in DEFAULT_BLOG_POSTS.
DEFAULT_BLOG_POST_SNIPPETS = {
    "html-component-render-preview": [
        (
            "snippets",
            {
                "title": "A complete HTML component",
                "description": "This sample is intentionally dependency-free. Use Render preview to see the exact document the code describes.",
                "snippets": [
                    {
                        "title": "component.html",
                        "language": "html",
                        "render_preview": True,
                        "code": "<!doctype html>\n<html lang=\"en\">\n<head>\n  <meta charset=\"utf-8\">\n  <style>\n    :root { color-scheme: light; font-family: system-ui, sans-serif; }\n    body { margin: 0; padding: 2rem; background: #f5f2ea; color: #1d1b18; }\n    .surface { max-width: 28rem; margin: auto; padding: 1.5rem; border: 1px solid #d9d2c5; border-radius: 1rem; background: #fffdf8; box-shadow: 0 1rem 3rem #1d1b181c; }\n    .eyebrow { margin: 0 0 .5rem; color: #0b57d0; font: 600 .68rem/1.2 ui-monospace, monospace; letter-spacing: .14em; text-transform: uppercase; }\n    h1 { margin: 0; font-size: 1.7rem; line-height: 1.05; }\n    p { color: #6c685f; line-height: 1.6; }\n    a { display: inline-flex; padding: .65rem .9rem; border-radius: .5rem; background: #0b57d0; color: white; text-decoration: none; font-weight: 600; }\n  </style>\n</head>\n<body>\n  <main class=\"surface\">\n    <p class=\"eyebrow\">component / html</p>\n    <h1>A page can be a document again.</h1>\n    <p>This small surface is readable as source and useful when rendered.</p>\n    <a href=\"/blog/\">Read the field notes →</a>\n  </main>\n</body>\n</html>",
                    },
                ],
            },
        )
    ],
    "formint-pos-data-model": [
        (
            "snippets",
            {
                "title": "The code, end to end",
                "description": "The core schema and entrypoint — the patterns LMS and other projects borrow.",
                "snippets": [
                    {
                        "title": "SQLite schema (Diesel up.sql)",
                        "language": "sql",
                        "code": "CREATE TABLE sales (\n  id INTEGER PRIMARY KEY AUTOINCREMENT,\n  terminal_id TEXT NOT NULL,\n  total_cents INTEGER NOT NULL,\n  payment_method TEXT NOT NULL,\n  created_at TEXT NOT NULL DEFAULT (datetime('now'))\n);\n\nCREATE TABLE sale_items (\n  id INTEGER PRIMARY KEY AUTOINCREMENT,\n  sale_id INTEGER NOT NULL REFERENCES sales(id),\n  product_id TEXT NOT NULL,\n  quantity INTEGER NOT NULL,\n  unit_cents INTEGER NOT NULL\n);",
                    },
                    {
                        "title": "Rust model (src-tauri/src/db/models.rs)",
                        "language": "rust",
                        "code": "#[derive(Queryable, Insertable, Serialize)]\n#[diesel(table_name = crate::db::schema::sales)]\npub struct Sale {\n    pub id: i32,\n    pub terminal_id: String,\n    pub total_cents: i32,\n    pub payment_method: String,\n    pub created_at: String,\n}",
                    },
                    {
                        "title": "Diesel migration (up.sql)",
                        "language": "sql",
                        "code": "-- Loyalty + refunds land on top of the core schema.\nALTER TABLE sales ADD COLUMN loyalty_points INTEGER NOT NULL DEFAULT 0;\n\nCREATE TABLE refunds (\n  id INTEGER PRIMARY KEY AUTOINCREMENT,\n  sale_id INTEGER NOT NULL REFERENCES sales(id),\n  amount_cents INTEGER NOT NULL,\n  reason TEXT NOT NULL,\n  created_at TEXT NOT NULL DEFAULT (datetime('now'))\n);",
                    },
                    {
                        "title": "Tauri command (invoice PDF)",
                        "language": "rust",
                        "code": "#[tauri::command]\npub fn generate_invoice(sale_id: i32, state: State<AppState>) -> Result<String, String> {\n    let conn = &mut state.pool.get().map_err(|e| e.to_string())?;\n    let sale: Sale = sales::table\n        .find(sale_id)\n        .first(conn)\n        .map_err(|e| e.to_string())?;\n    let items: Vec<SaleItem> = sale_items::table\n        .filter(sale_items::sale_id.eq(sale_id))\n        .load(conn)\n        .map_err(|e| e.to_string())?;\n    render_invoice_pdf(&sale, &items)\n}",
                    },
                ],
            },
        )
    ],
    "structa-lms-content-model": [
        (
            "snippets",
            {
                "title": "The content model",
                "description": "How the LMS models content — the pattern the CMS site builder generalizes.",
                "snippets": [
                    {
                        "title": "Wagtail course page",
                        "language": "python",
                        "code": "class CoursePage(Page):\n    title = models.CharField(max_length=255)\n    description = RichTextField(blank=True)\n    price_cents = models.IntegerField(default=0)\n    curriculum = StreamField([\n        ('lesson', LessonBlock()),\n        ('quiz', QuizBlock()),\n    ], use_json_field=True)\n\n    content_panels = Page.content_panels + [\n        FieldPanel('description'),\n        FieldPanel('price_cents'),\n        FieldPanel('curriculum'),\n    ]",
                    },
                    {
                        "title": "Enrollment (django-fusion)",
                        "language": "python",
                        "code": "from django_fusion.routes import ModelViewset\n\nclass EnrollmentViewset(ModelViewset):\n    model = Enrollment\n    fields = ['id', 'course', 'user', 'progress', 'completed_at']",
                    },
                ],
            },
        )
    ],
    "operit-block-library": [
        (
            "snippets",
            {
                "title": "The building blocks",
                "description": "The pieces that make a site content-driven — copy them into any Fusion project.",
                "snippets": [
                    {
                        "title": "A StreamField section block",
                        "language": "python",
                        "code": "class HeroBlock(blocks.StructBlock):\n    badge = blocks.CharBlock(max_length=80, required=False)\n    title = blocks.CharBlock(max_length=200)\n    subtitle = blocks.TextBlock(required=False)\n    primary_cta = ButtonBlock(required=False)\n\n    class Meta:\n        template = 'content/blocks/hero.html'\n        label = 'Hero'\n",
                    },
                    {
                        "title": "Server-rendered fragment",
                        "language": "html",
                        "code": "<section class=\"container-fusion py-20 text-center\">\n  <h1 class=\"text-4xl font-bold sm:text-6xl\">{{ value.title }}</h1>\n  {% if value.subtitle %}<p class=\"mx-auto mt-6 max-w-2xl text-lg text-op-muted\">{{ value.subtitle }}</p>{% endif %}\n</section>",
                    },
                ],
            },
        )
    ],
}


# Screenshot variants for the deep-dive posts — a name, an optional image URL
# (empty here so the stylized screen frame renders), a caption and a
# hyperlink per variant. Editors can drop real screenshot URLs in the admin.
DEFAULT_BLOG_POST_VARIANTS = {
    "html-component-render-preview": [
        (
            "variant",
            {
                "name": "Rendered component",
                "screenshot_url": "/static/related/formints/standard-checkout.jpg",
                "caption": "A real product surface from the same preview collection — the visual counterpart to the HTML sample.",
                "link_label": "Open the product preview",
                "link_href": "/products/preview/standard/",
            },
        ),
        (
            "variant",
            {
                "name": "Operational surface",
                "screenshot_url": "/static/related/formints/pro-admin-dashboard.jpg",
                "caption": "A second collected capture shows how a component grows into an operational product surface.",
                "link_label": "See Operit POS Pro",
                "link_href": "/products/",
            },
        ),
    ],
    "formint-pos-data-model": [
        (
            "variant",
            {
                "name": "Community terminal",
                "caption": "The free, offline-first single-terminal edition.",
                "link_label": "Preview Community",
                "link_href": "/products/formint-pos/preview/community/",
            },
        ),
        (
            "variant",
            {
                "name": "Cloud dashboard",
                "caption": "The hosted multi-terminal master, managed for you.",
                "link_label": "Preview Cloud",
                "link_href": "/products/preview/cloud/",
            },
        ),
    ],
    "structa-lms-content-model": [
        (
            "variant",
            {
                "name": "Course page",
                "caption": "A lesson + quiz curriculum composed in a Wagtail StreamField.",
                "link_label": "See Custom Platforms LMS",
                "link_href": "/products/",
            },
        ),
    ],
    "operit-block-library": [
        (
            "variant",
            {
                "name": "Block library",
                "caption": "The StreamField blocks this very site is composed from.",
                "link_label": "See Loop",
                "link_href": "/products/",
            },
        ),
    ],
}


# ── Product pages ───────────────────────────────────────────────────
# One ProductPage per product, created as children of the Products page so
# /products/ lists them (get_product_cards) and each gets /products/<slug>/.
# Each page is a reference document: overview + tech stack + editions with
# per-edition pricing + visual previews. Implementation references live in
# the linked engineering posts, never on product pages.

# Product pages retired from the catalogue. The seed retires them from the
# tree (see the product retirement loop in ``handle()``) and removes their
# catalog snippet rows so no catalog surface links at a deleted page.
#
# Two generations are listed: the original software pages (superseded once
# the events company started selling its own tools) and the awards pages the
# catalogue carried before the dummy brand set below.
RETIRED_PRODUCT_SLUGS = (
    "structa-lms",
    "structa-cms",
    "custom-platform",
    "structa-assistant",
    "champion-cup",
    "signature-trophy",
    "merit-medal",
    "commemorative-plaque",
)

DEFAULT_PRODUCT_PAGES = {
    "signalroom": {
        "title": "Signalroom",
        "version": "2.4",
        "logo_style": "spark",
        "category": "application",
        "tagline": "Live polling, Q&A and room sentiment for the conferences you run.",
        "hero": [
            (
                "hero",
                {
                    "title": "Signalroom",
                    "subtitle": "Ask the room a question and watch the answer arrive — polls, Q&A and sentiment for the conferences and webinars we run together.",
                    "primary_cta": {"label": "See the plans", "href": "/products/signalroom/#editions", "style": "secondary"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "trusted_by": "Polls · Q&A · Sentiment",
                },
            )
        ],
        "body": (
            "<p>Signalroom is the audience layer we run on our own conferences: a browser "
            "page your attendees open, and a console the host drives. Nothing to install, "
            "and no accounts for the audience.</p>"
            "<p>Polls, Q&A and word clouds run live on the room screen; questions are "
            "upvoted and moderated before they reach the stage, and every answer is "
            "exported as CSV the moment the session ends.</p>"
        ),
        "tech": [
            (
                "tech",
                {
                    "eyebrow": "the specification",
                    "title": "What Signalroom is built on",
                    "items": [
                        "Browser-based audience page — no install",
                        "Host console with a moderation queue",
                        "Live charts and word clouds",
                        "Upvoted Q&A with an anonymous option",
                        "CSV export of every session",
                    ],
                },
            )
        ],
        "editions": [
            (
                "editions",
                {
                    "eyebrow": "Plans",
                    "title": "Three plans, one session limit each",
                    "description": "Every plan carries the same polls, Q&A and export; the difference is room size and how much production support runs alongside.",
                    "editions": [
                        {
                            "name": "Room",
                            "tagline": "For a single session in one room.",
                            "price": "$29",
                            "period": "/ per event",
                            "features": ["Up to 100 attendees", "Polls and Q&A", "Session CSV export"],
                            "cta_label": "Book a room",
                            "cta_href": "/contact/",
                            "featured": False,
                            "tier": "default",
                        },
                        {
                            "name": "Hall",
                            "tagline": "The standard plan for a full conference day.",
                            "price": "$79",
                            "period": "/ per event",
                            "offer_label": "Most booked",
                            "features": ["Up to 500 attendees", "Everything in Room", "Moderation queue and upvotes", "Branded room page"],
                            "cta_label": "Book a hall",
                            "cta_href": "/contact/",
                            "featured": True,
                            "tier": "default",
                        },
                        {
                            "name": "Festival",
                            "tagline": "For a multi-room programme.",
                            "price": "$189",
                            "period": "/ per event",
                            "features": ["Unlimited attendees", "Everything in Hall", "Multi-room console", "On-call producer during the event"],
                            "cta_label": "Plan a festival",
                            "cta_href": "/contact/",
                            "featured": False,
                            "tier": "outline",
                        },
                    ],
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "What runs in every session",
                    "features": [
                        {"icon": "record", "title": "Polls that open on cue", "description": "The host opens a poll and the room answers on its own phone; results land on the screen as they arrive."},
                        {"icon": "shortlist", "title": "Q&A before the stage", "description": "Questions are upvoted and moderated in the queue, so the speaker gets the room's real questions."},
                        {"icon": "room", "title": "The room, exported", "description": "Every poll, question and sentiment score ships as CSV the moment the session closes."},
                    ],
                },
            )
        ],
        "faq": [
            (
                "faq",
                {
                    "title": "Signalroom questions",
                    "items": [
                        {"question": "Do attendees need an account?", "answer": "No. The audience opens a link and answers; only the host console needs a login."},
                        {"question": "Can we brand the room page?", "answer": "Yes, from the Hall plan up — logo, colours and a welcome line on the audience page."},
                        {"question": "What happens to the data afterwards?", "answer": "You export it as CSV the same day, and we delete the session data after thirty days unless you ask us to keep it."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Put a question to the room at your next event",
                    "subtitle": "Send the session, the date and the room size — we send a plan, a price and a link to share.",
                    "primary_cta": {"label": "Start an order", "href": "/contact/", "style": "white"},
                    "secondary_cta": {"label": "See the webinar library", "href": "/webinars/", "style": "outline"},
                },
            )
        ],
    },
    "runbook": {
        "title": "Runbook",
        "version": "1.9",
        "logo_style": "ascent",
        "category": "application",
        "tagline": "The run-of-show and speaker-prep workspace behind every programme.",
        "hero": [
            (
                "hero",
                {
                    "title": "Runbook",
                    "subtitle": "Cue times, speaker notes and handoffs in one document the whole team edits — the running order we build every programme on.",
                    "primary_cta": {"label": "See the plans", "href": "/products/runbook/#editions", "style": "secondary"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "trusted_by": "Cues · Speakers · Handoffs",
                },
            )
        ],
        "body": (
            "<p>Runbook is where the programme lives until the day: the running order "
            "with cue times, who is on stage, what changes hands when, and the calls the "
            "room needs to hear.</p>"
            "<p>Speakers get their own prep view — slot, timing, slide upload and a "
            "rehearsal checklist — while production works the shared timeline, so nobody "
            "is arranging the same evening twice.</p>"
        ),
        "tech": [
            (
                "tech",
                {
                    "eyebrow": "the specification",
                    "title": "What Runbook is built on",
                    "items": [
                        "Shared running order with cue times",
                        "Per-speaker prep view and slot card",
                        "Slide upload with version history",
                        "Rehearsal mode with a live clock",
                        "Printable call sheet per room",
                    ],
                },
            )
        ],
        "editions": [
            (
                "editions",
                {
                    "eyebrow": "Plans",
                    "title": "Three plans, by team size",
                    "description": "Every plan carries the same running order and speaker prep; the difference is how many programmes and people share it.",
                    "editions": [
                        {
                            "name": "Solo",
                            "tagline": "For one organiser and one programme.",
                            "price": "$19",
                            "period": "/ per month",
                            "features": ["1 running order", "Unlimited speakers", "Printable call sheet"],
                            "cta_label": "Start solo",
                            "cta_href": "/contact/",
                            "featured": False,
                            "tier": "default",
                        },
                        {
                            "name": "Studio",
                            "tagline": "The standard plan for a programme team.",
                            "price": "$59",
                            "period": "/ per month",
                            "offer_label": "Most teams",
                            "features": ["5 running orders", "Everything in Solo", "Speaker prep portal", "Rehearsal clock"],
                            "cta_label": "Start a studio plan",
                            "cta_href": "/contact/",
                            "featured": True,
                            "tier": "default",
                        },
                        {
                            "name": "Agency",
                            "tagline": "For teams running several clients' programmes.",
                            "price": "$149",
                            "period": "/ per month",
                            "features": ["Unlimited running orders", "Everything in Studio", "Client-ready exports", "Shared team library"],
                            "cta_label": "Start an agency plan",
                            "cta_href": "/contact/",
                            "featured": False,
                            "tier": "outline",
                        },
                    ],
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "What every running order carries",
                    "features": [
                        {"icon": "programme", "title": "Cue times that hold", "description": "Every segment carries a start time, a duration and an owner, and the day recalculates when one moves."},
                        {"icon": "register", "title": "Speakers prepared", "description": "Each speaker sees their own slot, timing and checklist, and uploads slides into the order in one place."},
                        {"icon": "format", "title": "Handoffs written down", "description": "What changes hands, to whom, and with which cue — the part of the day that usually only lives in someone's head."},
                    ],
                },
            )
        ],
        "faq": [
            (
                "faq",
                {
                    "title": "Runbook questions",
                    "items": [
                        {"question": "Can I print the call sheet?", "answer": "Yes — each room gets its own printable sheet with cues, contacts and timings."},
                        {"question": "Does it work offline on the day?", "answer": "The call sheet prints, and the live view reloads from cache if the venue wifi drops."},
                        {"question": "How does the speaker portal work?", "answer": "Invite a speaker by email and they see their slot, checklist and upload space without a full account."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Build the running order for your next programme",
                    "subtitle": "Send the programme and the date — we send a plan, a price and a workspace you can start editing today.",
                    "primary_cta": {"label": "Start an order", "href": "/contact/", "style": "white"},
                    "secondary_cta": {"label": "See the webinar library", "href": "/webinars/", "style": "outline"},
                },
            )
        ],
    },
    "seatmap": {
        "title": "Seatmap",
        "version": "1.2",
        "logo_style": "isometric",
        "category": "application",
        "tagline": "Floorplans, table plans and guest check-in for dinners and award nights.",
        "hero": [
            (
                "hero",
                {
                    "title": "Seatmap",
                    "subtitle": "The room as a plan: tables, seats, sponsors and the walk from the door to the stage — drawn once and shared with everyone on it.",
                    "primary_cta": {"label": "See the plans", "href": "/products/seatmap/#editions", "style": "secondary"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "trusted_by": "Plans · Guests · Check-in",
                },
            )
        ],
        "body": (
            "<p>Seatmap turns the room into a plan before the doors open: tables, seats, "
            "sponsors and the walk between the entrance and the stage.</p>"
            "<p>Guests check in by name or QR at the door, so the room fills without a "
            "spreadsheet and the table plan stays current when a guest moves.</p>"
        ),
        "tech": [
            (
                "tech",
                {
                    "eyebrow": "the specification",
                    "title": "What Seatmap is built on",
                    "items": [
                        "Drag-and-drop floorplan with named tables",
                        "Guest list with dietary and access notes",
                        "QR and name check-in at the door",
                        "Sponsor and VIP seating flags",
                        "Printable plan and door list",
                    ],
                },
            )
        ],
        "editions": [
            (
                "editions",
                {
                    "eyebrow": "Plans",
                    "title": "Three plans, by room size",
                    "description": "Every plan carries the same floorplan and guest list; the difference is how many rooms and doors it covers.",
                    "editions": [
                        {
                            "name": "Table",
                            "tagline": "For a single dinner table plan.",
                            "price": "$24",
                            "period": "/ per event",
                            "features": ["1 room, up to 10 tables", "Guest list import", "Door list PDF"],
                            "cta_label": "Plan a table",
                            "cta_href": "/contact/",
                            "featured": False,
                            "tier": "default",
                        },
                        {
                            "name": "Ballroom",
                            "tagline": "The standard plan for a full evening.",
                            "price": "$69",
                            "period": "/ per event",
                            "offer_label": "Most booked",
                            "features": ["3 rooms, unlimited tables", "Everything in Table", "QR check-in", "Dietary and access notes"],
                            "cta_label": "Plan a ballroom",
                            "cta_href": "/contact/",
                            "featured": True,
                            "tier": "default",
                        },
                        {
                            "name": "Venue",
                            "tagline": "For a venue or a multi-day programme.",
                            "price": "$189",
                            "period": "/ per event",
                            "features": ["Unlimited rooms", "Everything in Ballroom", "Multi-door check-in", "On-site plan support"],
                            "cta_label": "Plan a venue",
                            "cta_href": "/contact/",
                            "featured": False,
                            "tier": "outline",
                        },
                    ],
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "What every plan carries",
                    "features": [
                        {"icon": "room", "title": "The floor, drawn once", "description": "Tables and seats are dragged into place and shared with everyone working the room."},
                        {"icon": "register", "title": "Guests, not a spreadsheet", "description": "Names, dietary notes, access needs and table assignments in one list that follows the guest."},
                        {"icon": "shortlist", "title": "Check-in at the door", "description": "A QR or name search at the door keeps the room current without a queue of paper."},
                    ],
                },
            )
        ],
        "faq": [
            (
                "faq",
                {
                    "title": "Seatmap questions",
                    "items": [
                        {"question": "Can I move a guest after the plan is printed?", "answer": "Yes — the plan reprints and the door list updates on the next sync."},
                        {"question": "Does it work without wifi at the door?", "answer": "Yes. The door app caches the guest list and syncs check-ins when the connection returns."},
                        {"question": "Can sponsors be flagged?", "answer": "Yes — flag a table or a seat as sponsor or VIP and it appears on the plan, the door list and the room signage."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Plan the room before the doors open",
                    "subtitle": "Send the room, the guest count and the date — we send a plan, a price and a floorplan to start from.",
                    "primary_cta": {"label": "Start an order", "href": "/contact/", "style": "white"},
                    "secondary_cta": {"label": "See the webinar library", "href": "/webinars/", "style": "outline"},
                },
            )
        ],
    },
    "debrief": {
        "title": "Debrief",
        "version": "0.9",
        "logo_style": "research",
        "category": "application",
        "tagline": "Post-event reporting: attendance, session scores and NPS in one report.",
        "hero": [
            (
                "hero",
                {
                    "title": "Debrief",
                    "subtitle": "What the room told you — attendance, session scores, NPS and the open comments — turned into one report you can send the same week.",
                    "primary_cta": {"label": "See the plans", "href": "/products/debrief/#editions", "style": "secondary"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "trusted_by": "Attendance · Scores · NPS",
                },
            )
        ],
        "body": (
            "<p>Debrief collects what the room said — attendance, session scores, NPS "
            "and the open comments — and turns it into one report you can send the same "
            "week.</p>"
            "<p>It is the free tier of the toolset: connect a registration list or a "
            "Signalroom session, and the report builds itself.</p>"
        ),
        "tech": [
            (
                "tech",
                {
                    "eyebrow": "the specification",
                    "title": "What Debrief is built on",
                    "items": [
                        "Attendance and no-show summary",
                        "Session scores with confidence counts",
                        "NPS with comment themes",
                        "One-page report, exportable as PDF",
                        "Imports from Signalroom and registration CSVs",
                    ],
                },
            )
        ],
        "editions": [
            (
                "editions",
                {
                    "eyebrow": "Plans",
                    "title": "Three plans, by programme size",
                    "description": "Every plan carries the same report; the difference is how many events it reads and who it is shared with.",
                    "editions": [
                        {
                            "name": "Single event",
                            "tagline": "For one event and one report.",
                            "price": "$0",
                            "period": "/ per event",
                            "features": ["One event report", "Attendance and NPS", "PDF export"],
                            "cta_label": "Start free",
                            "cta_href": "/contact/",
                            "featured": False,
                            "tier": "default",
                        },
                        {
                            "name": "Season",
                            "tagline": "For a season of events, compared.",
                            "price": "$49",
                            "period": "/ per season",
                            "offer_label": "Best value",
                            "features": ["Up to 10 events", "Everything in Single event", "Cross-event comparison", "Comment themes"],
                            "cta_label": "Start a season plan",
                            "cta_href": "/contact/",
                            "featured": True,
                            "tier": "default",
                        },
                        {
                            "name": "Programme",
                            "tagline": "For a programme that never stops.",
                            "price": "$149",
                            "period": "/ per season",
                            "features": ["Unlimited events", "Everything in Season", "Team sharing", "Custom branding on the report"],
                            "cta_label": "Start a programme plan",
                            "cta_href": "/contact/",
                            "featured": False,
                            "tier": "outline",
                        },
                    ],
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "What every report carries",
                    "features": [
                        {"icon": "register", "title": "Attendance, honest", "description": "Registered, attended and no-show counts per session, not a single headline number for the day."},
                        {"icon": "shortlist", "title": "Scores with a count", "description": "Every session score ships with how many people answered it, so a five from four reads as a five from four."},
                        {"icon": "judging", "title": "NPS with the reasons", "description": "The score and the comment themes that explain it, grouped the week the report runs."},
                    ],
                },
            )
        ],
        "faq": [
            (
                "faq",
                {
                    "title": "Debrief questions",
                    "items": [
                        {"question": "Why is the single-event plan free?", "answer": "Because one report is the easiest way to show what the toolset sees. The paid plans cover more events and sharing."},
                        {"question": "Where does the data come from?", "answer": "Registration lists, Signalroom sessions and your own survey CSV — whichever you already have."},
                        {"question": "Can I edit the report before sending it?", "answer": "Yes. The report is yours to edit; the PDF export carries whatever you last saved."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Send one report instead of a spreadsheet",
                    "subtitle": "Connect the last event you ran — we build the first report on the free plan and show you the next season's price.",
                    "primary_cta": {"label": "Start an order", "href": "/contact/", "style": "white"},
                    "secondary_cta": {"label": "See the webinar library", "href": "/webinars/", "style": "outline"},
                },
            )
        ],
    },
}


# ── Restored events content ─────────────────────────────────────────────
# The events and tools pages were authored in the Wagtail admin — business
# events across the Gulf, Levant and North Africa, plus the tool catalogue
# — and captured here as raw StreamField payloads. The seed emits them
# verbatim, so a ``--force`` run rebuilds those pages instead of restoring
# the retired platform copy. Edit ``seed_data/events_content.json`` (or the
# pages themselves and re-capture) rather than re-typing content here.
EVENTS_CONTENT = json.loads(
    (Path(__file__).resolve().parents[2] / "seed_data" / "events_content.json").read_text(
        encoding="utf-8"
    )
)


def _events_fields(page: str, *names: str) -> dict:
    """Seed kwargs for ``page`` limited to the named, non-empty fields."""
    payload = EVENTS_CONTENT[page]
    return {name: payload[name] for name in names if payload.get(name)}


DEFAULT_HOME_CONTENT = _events_fields("HomePage", "hero", "cta")
DEFAULT_HOME_OUTCOMES = _events_fields("HomePage", "outcomes")
DEFAULT_HOME_BLOG = _events_fields("HomePage", "blog")

# The About page keeps the events narrative (hero + closing CTA + body) on
# top of the shared section stacks below.
EVENTS_ABOUT_CONTENT = _events_fields("AboutPage", "hero", "body")

# Section stacks shared by About / Features / Pricing / Brand.
DEFAULT_ABOUT_SECTIONS = _events_fields(
    "AboutPage", "stats", "features", "testimonials", "pricing", "cta"
)

# The tool catalogue published at /products/ carries its own copy.
EVENTS_PRODUCTS_CONTENT = _events_fields(
    "ProductsPage",
    "hero",
    "body",
    "stats",
    "features",
    "testimonials",
    "pricing",
    "faq",
    "cta",
)

# The dedicated FAQ page.
DEFAULT_FAQ_SECTIONS = _events_fields("FaqPage", "faq")
EVENTS_FAQ_CONTENT = _events_fields("FaqPage", "hero", "cta")


DEFAULT_TEAM_SECTIONS = {
    "hero": [
        (
            "hero",
            {
                "title": "The people in the room",
                "subtitle": "A small team that programmes the events, hosts the day, produces the awards and writes it all up afterwards.",
                "primary_cta": {"label": "Meet the founder", "href": "/about/founder/", "style": "secondary"},
                "secondary_cta": {"label": "Contact us", "href": "/contact/", "style": "white"},
            },
        )
    ],
    "body": (
        "<p>custom-platform is a working team rather than an agency roster: the same people "
        "plan the programme, run the room and produce the awards, which is why the "
        "promises on the event page match what happens on the day.</p>"
    ),
    "team": [
        (
            "team",
            {
                "title": "Who does what",
                "description": "Five functions, one team. Everyone is reachable before, during and after the event.",
                "members": [
                    {
                        "name": "Mahmoud",
                        "role": "Founder & programme lead",
                        "bio": "Sets the question each event answers, curates the speakers and hosts the day.",
                        "initials": "ME",
                        "links": [
                            {"platform": "LinkedIn", "url": "https://linkedin.com/in/mammhoud"},
                            {"platform": "GitHub", "url": "https://github.com/mammhoud"},
                        ],
                    },
                    {
                        "name": "Programme desk",
                        "role": "Sessions & speakers",
                        "bio": "Builds the run sheet, briefs every speaker, and keeps the day to time.",
                        "initials": "PD",
                        "links": [],
                    },
                    {
                        "name": "Awards studio",
                        "role": "Cups, medals & plaques",
                        "bio": "Handles engraving, boxes and delivery so every award reaches the venue intact.",
                        "initials": "AS",
                        "links": [],
                    },
                    {
                        "name": "Editorial desk",
                        "role": "Notes & articles",
                        "bio": "Writes up the sessions worth keeping and sends the notes within two working days.",
                        "initials": "ED",
                        "links": [],
                    },
                    {
                        "name": "Partnerships",
                        "role": "Sponsors & venues",
                        "bio": "Finds the rooms, agrees the sponsor terms, and makes sure neither steers the programme.",
                        "initials": "PA",
                        "links": [],
                    },
                ],
            },
        )
    ],
    "cta": [
        (
            "cta",
            {
                "title": "Come and meet us in the room",
                "subtitle": "The webinar library lists every public session; the contact page reaches the whole team.",
                "primary_cta": {"label": "See upcoming sessions", "href": "/webinars/", "style": "white"},
                "secondary_cta": {"label": "Back to About", "href": "/about/", "style": "outline"},
            },
        )
    ],
}


DEFAULT_FOUNDER_SECTIONS = {
    "hero": [
        (
            "hero",
            {
                "title": "Mahmoud",
                "subtitle": "Founder and programme lead — the person who sets the question, hosts the day and hands out the awards.",
                "primary_cta": {"label": "Meet the team", "href": "/about/team/", "style": "secondary"},
                "secondary_cta": {"label": "Contact", "href": "/contact/", "style": "white"},
                "trusted_by": "Programmes · Hosting · Awards",
            },
        )
    ],
    "body": (
        "<p>Mahmoud started custom-platform after years of watching good conferences "
        "waste a room: three tracks nobody could follow, panels that agreed with each "
        "other, and a follow-up email that never arrived.</p>"
        "<p>The format here is the correction. One question per event, speakers who run "
        "the businesses they describe, programmed roundtables, and notes published "
        "within two working days.</p>"
        "<p>He still hosts most of the public programme himself, and signs off the "
        "engraving on every award before it leaves the studio.</p>"
    ),
    "tech": [
        (
            "tech",
            {
                "eyebrow": "the operation",
                "title": "What the programme runs on",
                "description": "The parts of the operation that have to work on the day.",
                "items": ["Programme planning", "Speaker briefing", "Registration", "Live streaming", "Venue partners", "Catering", "Engraving", "Awards logistics", "Editorial", "Photography"],
            },
        )
    ],
    "features": [
        (
            "features",
            {
                "eyebrow": "how the work gets done",
                "title": "Four habits that show up in every event",
                "description": "The principles behind the programme, the room and the awards.",
                "features": [
                    {
                        "icon": "M13 10V3L4 14h7v7l9-11h-7z",
                        "title": "One question",
                        "description": "Every session has to answer the question the event was built around, or it does not go on the programme.",
                    },
                    {
                        "icon": "M12 2l8 4v6c0 5-3.5 8-8 10-4.5-2-8-5-8-10V6l8-4z",
                        "title": "The room is programmed",
                        "description": "Roundtables, seating and breaks are designed so the right people meet on purpose.",
                    },
                    {
                        "icon": "M4 5h16v14H4z M4 12h16",
                        "title": "Bilingual by default",
                        "description": "Arabic and English programmes, slides and notes are produced together, not translated afterwards.",
                    },
                    {
                        "icon": "M3 3v18h18M7 15l4-4 3 3 5-6",
                        "title": "The follow-up is the product",
                        "description": "If the notes and recording do not arrive, the event did not happen — so they always do.",
                    },
                ],
            },
        )
    ],
    "cta": [
        (
            "cta",
            {
                "title": "Bring a question worth a room",
                "subtitle": "Tell us the decision your team is facing and we will tell you whether an event is the right way to answer it.",
                "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                "secondary_cta": {"label": "See upcoming sessions", "href": "/webinars/", "style": "outline"},
            },
        )
    ],
}


DEFAULT_STARTUP_SECTIONS = {
    "hero": [
        (
            "hero",
            {
                "title": "The story",
                "subtitle": "How custom-platform went from a single-room meetup to a programme of conferences, webinars and award nights.",
                "primary_cta": {"label": "See upcoming sessions", "href": "/webinars/", "style": "secondary"},
                "secondary_cta": {"label": "Meet the founder", "href": "/about/founder/", "style": "white"},
                "trusted_by": "2019 · one room → 2026 · a season of events",
            },
        )
    ],
    "body": (
        "<p>It started with twelve people in a borrowed meeting room and one question "
        "about pricing. The format worked, so it was repeated — and the repeatable parts "
        "became the programme: the brief, the run sheet, the notes, the awards.</p>"
    ),
    "process": [
        (
            "process",
            {
                "eyebrow": "the timeline",
                "title": "From one room to a season",
                "description": "Each step added one piece of the operation rather than a new audience.",
                "steps": [
                    {
                        "title": "2019–2021 · The first rooms",
                        "description": "Small roundtables in borrowed rooms, twelve people at a time, one question each. The notes went out by email the same week.",
                        "deliverable": "A repeatable format",
                    },
                    {
                        "title": "2022 · The first conference",
                        "description": "The roundtable format scaled to a single-track day: curated speakers, programmed breaks, and a written record afterwards.",
                        "deliverable": "A full-day programme",
                    },
                    {
                        "title": "2023 · Webinars",
                        "description": "The same format moved online, recorded and edited, so people who could not travel still got the session.",
                        "deliverable": "A recorded programme",
                    },
                    {
                        "title": "2024 · The awards",
                        "description": "The season needed an ending, so the awards night was added — and the cups and medals started being produced in-house.",
                        "deliverable": "An awards programme",
                    },
                    {
                        "title": "2025–2026 · A season",
                        "description": "Conferences, webinars, roundtables and award nights now run as one programme across six cities and online.",
                        "deliverable": "A year-round programme",
                    },
                ],
            },
        )
    ],
    "stats": [
        (
            "stats",
            {
                "title": "The story in numbers",
                "stats": [
                    {"value": "46", "suffix": "", "label": "Seeded pages"},
                    {"value": "6", "suffix": "", "label": "Languages"},
                    {"value": "19", "suffix": "", "label": "Page fragments"},
                    {"value": "3", "suffix": "", "label": "Platform editions"},
                ],
            },
        )
    ],
    "cta": [
        (
            "cta",
            {
                "title": "The next session is already in the library",
                "subtitle": "Conferences, webinars and the awards night — with dates, hosts and remaining seats.",
                "primary_cta": {"label": "See upcoming sessions", "href": "/webinars/", "style": "white"},
                "secondary_cta": {"label": "Read the About page", "href": "/about/", "style": "outline"},
            },
        )
    ],
}


class Command(BaseCommand):
    help = "Seed the landing Wagtail page tree with default content."

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help=(
                "Overwrite existing content fields with seed values "
                "(default: only backfill empty fields, preserving edits)."
            ),
        )
        parser.add_argument(
            "--refresh-product",
            metavar="SLUG",
            help=(
                "Refresh and publish one seeded ProductPage only (for example "
                "formint-pos), preserving unrelated editor-managed pages."
            ),
        )

    def handle(self, *args, **options):
        self.force = options.get("force", False)
        refresh_product = options.get("refresh_product")
        if refresh_product:
            self._refresh_product(refresh_product)
            return
        self.stdout.write("Seeding landing pages…")

        root = Page.objects.filter(depth=1).first()
        if root is None:
            self.stdout.write(self.style.ERROR("No root page — run migrations first."))
            return

        landing_models = {
            HomePage,
            AboutPage,
            ServicesPage,
            PhasePage,
            PromptPage,
            ProductsPage,
            FeaturesPage,
            BlogPage,
            BrandPage,
            PricingPage,
            ContactPage,
            FaqPage,
            PrivacyPage,
            ShopPage,
        }

        # Repoint-or-drop any Site that does not point at one of our landing
        # pages (Wagtail's migrations create a default site rooted on the
        # "Welcome" page, which we remove below).
        for site in Site.objects.all():
            try:
                rooted_in_landing = site.root_page.specific_class in landing_models
            except Page.DoesNotExist:  # pragma: no cover — orphaned pointer
                rooted_in_landing = False
            if not rooted_in_landing:
                self.stdout.write(f"Removing default site: {site.hostname}")
                site.delete()

        # ── Home page (root child) ──────────────────────────────────────
        # Create the owned page before deleting Wagtail's migration-time
        # "Welcome" sibling. Older treebeard versions calculate a new
        # sibling path from the current last child and can return None when
        # the root has just been emptied in a fresh TestCase database.
        home, created = self._get_or_create_child(
            root, HomePage, title="Home", slug="home", **DEFAULT_HOME_CONTENT
        )
        self._created(created, "home")

        # Remove Wagtail's default "Welcome" page and any other non-landing
        # root child now that the root has a valid landing sibling. This keeps
        # the command idempotent while making fresh test databases reliable.
        for child in root.get_children():
            if child.pk != home.pk and child.specific_class not in landing_models:
                self.stdout.write(f"Removing default page: {child.title} (slug={child.slug})")
                child.delete()

        site, _ = Site.objects.get_or_create(
            hostname="localhost",
            defaults={"port": 8074, "is_default_site": True, "root_page": home},
        )
        site.root_page = home
        site.save()
        self.stdout.write(f"Site root set to {home.title} (http://localhost:{site.port}/)")

        # ── Social auth apps ──────────────────────────────────────────
        self.stdout.write("Seeding social auth apps (GitHub + Google)…")
        from allauth.socialaccount.models import SocialApp

        for provider_id, name, client_id_key, secret_key in (
            ("github", "GitHub", "GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET"),
            ("google", "Google", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"),
        ):
            client_id = os.environ.get(client_id_key, "")
            secret = os.environ.get(secret_key, "")
            if client_id and secret:
                app, created = SocialApp.objects.get_or_create(
                    provider=provider_id,
                    defaults={"name": name, "client_id": client_id, "secret": secret},
                )
                if created:
                    app.sites.add(site)
                    self.stdout.write(f"  ✓ {name} SocialApp created")
                else:
                    app.sites.add(site)
                    self.stdout.write(f"  → {name} SocialApp already exists, site added")
            else:
                self.stdout.write(
                    f"  ⚠ {name} skipped — set {client_id_key}/{secret_key} env vars"
                )

        # ── About (the full document) ────────────────────────────────
        about, created = self._get_or_create_child(
            home,
            AboutPage,
            title="About Us",
            slug="about",
            # Events narrative — see EVENTS_CONTENT (seed_data/events_content.json).
            **EVENTS_ABOUT_CONTENT,
            # About tells the full story — stats, features, testimonials AND
            # the price sheet. The dedicated /pricing/ page carries the
            # per-product sheets on top.
            **DEFAULT_ABOUT_SECTIONS,
        )
        self._created(created, "about")

        # ── About → Team (subpage, /about/team/) ────────────────────────
        team, created = self._get_or_create_child(
            about,
            TeamPage,
            title="Team",
            slug="team",
            hero=DEFAULT_TEAM_SECTIONS["hero"],
            body=DEFAULT_TEAM_SECTIONS["body"],
            team=DEFAULT_TEAM_SECTIONS["team"],
            cta=DEFAULT_TEAM_SECTIONS["cta"],
        )
        self._created(created, "about:team")

        # ── About → Founder (subpage, /about/founder/) ───────────────────
        founder, created = self._get_or_create_child(
            about,
            FounderPage,
            title="Founder",
            slug="founder",
            hero=DEFAULT_FOUNDER_SECTIONS["hero"],
            body=DEFAULT_FOUNDER_SECTIONS["body"],
            tech=DEFAULT_FOUNDER_SECTIONS["tech"],
            features=DEFAULT_FOUNDER_SECTIONS["features"],
            cta=DEFAULT_FOUNDER_SECTIONS["cta"],
        )
        self._created(created, "about:founder")

        # ── About → Startup (subpage, /about/startup/) ───────────────────
        startup, created = self._get_or_create_child(
            about,
            StartupPage,
            title="Startup",
            slug="startup",
            hero=DEFAULT_STARTUP_SECTIONS["hero"],
            body=DEFAULT_STARTUP_SECTIONS["body"],
            process=DEFAULT_STARTUP_SECTIONS["process"],
            stats=DEFAULT_STARTUP_SECTIONS["stats"],
            cta=DEFAULT_STARTUP_SECTIONS["cta"],
        )
        self._created(created, "about:startup")

        # ── Services ────────────────────────────────────
        services, created = self._get_or_create_child(
            home,
            ServicesPage,
            title="Services",
            slug="services",
            hero=[
                (
                    "hero",
                    {
                        "title": "Conferences, webinars and award nights",
                        "subtitle": "We plan the programme, host the day and produce the awards \u2014 one team from the first brief to the notes afterwards.",
                        "primary_cta": {"label": "See upcoming sessions", "href": "/webinars/", "style": "secondary"},
                        "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                        "trusted_by": "Conferences · Webinars · Award nights",
                    },
                )
            ],
            body=(
                "<p>Three service lines: a full-day conference, a recorded webinar, or an "
                "award night with the cups and medals produced in-house.</p>"
                "<p>Every engagement ends the same way — a programme people followed, a "
                "room that worked, and a written record within two working days.</p>"
                "<p>We work in Arabic and English, in your venue or ours.</p>"
            ),
            **DEFAULT_SERVICES_SECTIONS,
            cta=DEFAULT_HOME_CONTENT["cta"],
        )
        self._created(created, "services")

        # ── Services → delivery phases + reusable implementation prompts ──
        phase_seed = [
            {
                "title": "Brief", "slug": "brief", "phase_number": 1,
                "phase_label": "brief",
                "body": "<p>Agree the question the event answers, who should be in the room, the format and the budget \u2014 before a venue or a speaker is booked.</p>",
                "outcomes": "A written brief\nAn audience and format\nA budget and success measure",
                "prompts": [{
                    "title": "Scope the event",
                    "slug": "scope-the-event",
                    "prompt": "Turn our business question into an event brief: the audience, the question the day answers, the format, the budget and what would make it worth repeating.",
                    "context": "Use this before a venue, a sponsor or a speaker is committed.",
                    "output": "A one-page brief with audience, format, budget and an acceptance measure.",
                    "tool": "Brief",
                }],
            },
            {
                "title": "Programme", "slug": "programme", "phase_number": 2,
                "phase_label": "programme",
                "body": "<p>Curate the speakers, write the run sheet and brief every session lead on the question they are answering.</p>",
                "outcomes": "A timed run sheet\nBriefed speakers\nA session plan with breaks",
                "prompts": [{
                    "title": "Build the run sheet",
                    "slug": "build-the-run-sheet",
                    "prompt": "Draft a single-track run sheet for the day: sessions, speakers, timings, breaks and the question each session has to answer.",
                    "context": "Assume the venue, the speakers and the audience are already agreed.",
                    "output": "A timed run sheet with speaker briefs and the question behind each session.",
                    "tool": "Programme",
                }],
            },
            {
                "title": "Host", "slug": "host", "phase_number": 3,
                "phase_label": "host",
                "body": "<p>Run the room: registration, timing, questions, and the awards themselves \u2014 the part that cannot be re-shot.</p>",
                "outcomes": "A hosted day\nAwards presented\nAn audience that stayed",
                "prompts": [{
                    "title": "Write the host notes",
                    "slug": "write-the-host-notes",
                    "prompt": "Write the host notes for the day: the opening, the transitions between sessions, how questions are handled, the award announcements and the closing ask.",
                    "context": "The host is on stage alone and cannot read a script for an hour.",
                    "output": "Host notes with timings, names, pronunciation notes and a fallback for each segment.",
                    "tool": "Hosting",
                }],
            },
            {
                "title": "Publish", "slug": "publish", "phase_number": 4,
                "phase_label": "publish",
                "body": "<p>After the doors close: the notes, the recordings, the shortlist and the winners \u2014 out within two working days.</p>",
                "outcomes": "Session notes\nRecordings and photographs\nAn article that carries the argument",
                "prompts": [{
                    "title": "Write up the day",
                    "slug": "write-up-the-day",
                    "prompt": "Turn the recordings and notes into the follow-up: a summary per session, the shortlist and the winners, and the article that carries the argument past the event.",
                    "context": "The audience has already gone home; the write-up is what they keep.",
                    "output": "Session summaries, an award results page and one article ready to publish.",
                    "tool": "Editorial",
                }],
            },
        ]
        for phase_data in phase_seed:
            prompts = phase_data.pop("prompts")
            phase, phase_created = self._get_or_create_child(services, PhasePage, **phase_data)
            self._created(phase_created, f"services:phase:{phase.slug}")
            for prompt_data in prompts:
                prompt, prompt_created = self._get_or_create_child(phase, PromptPage, **prompt_data)
                self._created(prompt_created, f"services:phase:{phase.slug}:prompt:{prompt.slug}")

        # Retire phase pages from the previous (software-delivery) programme so
        # the Services page cannot link to a phase that no longer exists.
        seeded_phase_slugs = {data["slug"] for data in phase_seed}
        for child in list(services.get_children()):
            child_page = child.specific
            if (
                isinstance(child_page, PhasePage)
                and child_page.slug not in seeded_phase_slugs
            ):
                self.stdout.write(f"Removing retired phase page: {child_page.slug}")
                child_page.delete()

        # Backfill the every-event standard grid on an existing Services page
        # (empty on databases seeded before the events content).
        self._backfill_empty_fields(services, DEFAULT_SERVICES_STANDARD)

        # ── Service detail pages + assistant + courses landing ─────────
        # Root-level FeaturesPages so the Django road serves the same URLs the
        # Astro routes use (/conferences/, /webinars/, /award-nights/,
        # /assistant/, /courses/). Hidden from menus — they are reached from
        # service cards, CTAs and the calendar, not the header.
        for page_data in DEFAULT_SERVICE_DETAIL_PAGES:
            page, page_created = self._get_or_create_child(
                home, FeaturesPage, show_in_menus=False, **page_data
            )
            self._created(page_created, page_data["slug"])

        for page_data in (DEFAULT_ASSISTANT_PAGE,):
            page, page_created = self._get_or_create_child(
                home, FeaturesPage, show_in_menus=False, **page_data
            )
            self._created(page_created, page_data["slug"])

        # These event documents are live pages, so clear any stale redirect a
        # previous seed revision left behind when it retired the same slugs —
        # otherwise the redirect shadows the page it points away from.
        live_service_paths = [
            f"/{data['slug']}/"
            for data in (
                *DEFAULT_SERVICE_DETAIL_PAGES,
                DEFAULT_ASSISTANT_PAGE,
            )
        ]
        # Site-agnostic rows (site is null) shadow the page too, so match on
        # the path alone.
        stale_redirects = Redirect.objects.filter(old_path__in=live_service_paths)
        if stale_redirects.exists():
            self.stdout.write(
                f"Cleared stale service redirects: {stale_redirects.count()}"
            )
            stale_redirects.delete()

        # Retire the software-service documents the event service lines
        # replaced. Their URLs may be in search results, so each one keeps a
        # permanent redirect to /services/.
        for child in list(home.get_children()):
            child_page = child.specific
            if (
                isinstance(child_page, FeaturesPage)
                and child_page.slug in RETIRED_SERVICE_SLUGS
            ):
                Redirect.objects.update_or_create(
                    old_path=f"/{child_page.slug}/",
                    # Scoped to this site: Wagtail only matches redirects that
                    # belong to the request's site.
                    defaults={"redirect_link": "/services/", "site": site},
                )
                self.stdout.write(
                    f"Removing retired service page: {child_page.slug}"
                )
                child_page.delete()

        # Backfill the home conversion layer + related reading (new fields).
        self._backfill_empty_fields(home, DEFAULT_HOME_OUTCOMES)
        self._backfill_empty_fields(home, DEFAULT_HOME_BLOG)

        # ── Products (full document, like About) ───────────────────────
        products, created = self._get_or_create_child(
            home,
            ProductsPage,
            title="Tools",
            slug="products",
            projects=[],
            # The tool catalogue: four plans, one per product page.
            **EVENTS_PRODUCTS_CONTENT,
        )
        self._created(created, "products")
        # The catalogue page title is structural, not editor copy — the slug
        # stays ``products`` so every existing link keeps resolving.
        if products.title != "Tools":
            products.title = "Tools"
            products.save(update_fields=["title"])
            self.stdout.write("Renamed catalogue page to Tools")

        # ── Product pages (children of Products) ─────────────────────────
        # Rename cleanup — the POS product moved from slug ``forge-pos`` to
        # ``formint-pos`` (Operit POS). Rename in place BEFORE the creation loop
        # so an older page keeps its tree position (the flagship leads the
        # catalog); only delete when the new slug was already created.
        stale_forge = ProductPage.objects.filter(slug="forge-pos").first()
        if stale_forge is not None:
            if ProductPage.objects.filter(slug="formint-pos").exists():
                stale_forge.delete()
                self.stdout.write("Removed stale product page: forge-pos")
            else:
                stale_forge.slug = "formint-pos"
                # Legacy snippets are forbidden by ProductPage.clean(); clear
                # them before the rename save runs full_clean().
                if stale_forge.snippets:
                    stale_forge.snippets = []
                stale_forge.save()
                self.stdout.write("Renamed product page: forge-pos → formint-pos")

        # Each is a reference document with editions & pricing + snippets.
        for slug, product in DEFAULT_PRODUCT_PAGES.items():
            product_page, created = self._get_or_create_child(
                products,
                ProductPage,
                slug=slug,
                title=product["title"],
                category=product.get("category", "application"),
                tagline=product.get("tagline", ""),
                version=product.get("version", ""),
                logo_style=product.get("logo_style", "crest"),
                status=product.get("status", "live"),
                hidden=product.get("hidden", False),
                show_on_home=product.get("show_on_home", True),
                hero=product.get("hero", []),
                body=product.get("body", ""),
                tech=product.get("tech", []),
                editions=product.get("editions", []),
                comparison=product.get("comparison", []),
                applications=product.get("applications", []),
                gallery=product.get("gallery", []),
                features=product.get("features", []),
                faq=product.get("faq", []),
                cta=product.get("cta", []),
            )
            self._created(created, f"product:{slug}")

        # Rebrand reconciliation — the tool catalogue replaced the software
        # product pages. Delete product children whose slug is no longer in
        # DEFAULT_PRODUCT_PAGES so retired pages cannot linger in the grid.
        seeded_product_slugs = set(DEFAULT_PRODUCT_PAGES)
        for child in list(products.get_children()):
            child_page = child.specific
            if (
                isinstance(child_page, ProductPage)
                and child_page.slug not in seeded_product_slugs
            ):
                self.stdout.write(
                    f"Removing retired product page: {child_page.slug}"
                )
                child_page.delete()

        # Catalog flags follow the seed spec on every run. This keeps public
        # subproducts (vResume) out of the curated home/dropdown surfaces and
        # keeps internal libraries (ceptor-ai) explicitly ineligible even if a
        # stale database row predates these flags.
        for slug, product in DEFAULT_PRODUCT_PAGES.items():
            # Scope the backfill to this landing catalog. A shared Wagtail
            # database may contain another site's ProductPage with the same
            # slug; never mutate that page while refreshing landing content.
            page = products.get_children().filter(slug=slug).first()
            if page is None:
                continue
            page = page.specific
            if not isinstance(page, ProductPage):
                continue
            wanted_show_on_home = product.get("show_on_home", True)
            wanted_hidden = product.get("hidden", False)
            updates = []
            if page.show_on_home != wanted_show_on_home:
                page.show_on_home = wanted_show_on_home
                updates.append("show_on_home")
            if page.hidden != wanted_hidden:
                page.hidden = wanted_hidden
                updates.append("hidden")
            if updates:
                page.save(update_fields=updates)
                self.stdout.write(
                    f"Updated product flags: {slug} "
                    f"show_on_home={wanted_show_on_home} hidden={wanted_hidden}"
                )

        # Catalog order — product children follow DEFAULT_PRODUCT_PAGES so the
        # flagship (Operit POS) leads the tree on fresh DBs and after renames.
        desired_order = [slug for slug in DEFAULT_PRODUCT_PAGES]
        current_order = [
            c.slug
            for c in products.get_children().live()
            if isinstance(c.specific, ProductPage)
        ]
        if current_order != desired_order:
            placed = None
            for slug in desired_order:
                node = products.get_children().live().filter(slug=slug).first()
                if node is None:
                    continue
                if placed is None:
                    node.move(products, pos="first-child")
                else:
                    node.move(placed, pos="right")
                placed = node

        # Removed-product cleanup — django-bolt was dropped from the catalog
        # (its capability lives on inside Operit POS' Pro tier). Any page seeded
        # by an older revision is removed so the tree mirrors the catalog.
        stale_bolt = ProductPage.objects.filter(slug="django-bolt").first()
        if stale_bolt is not None:
            stale_bolt.delete()
            self.stdout.write("Removed removed-product page: django-bolt")

        # ── Blog (index grid, mirror of the frontend /blog) ───────────────
        blog, created = self._get_or_create_child(
            home,
            BlogPage,
            title="Blog",
            slug="blog",
            hero=[
                (
                    "hero",
                    {
                "title": "Ideas from real launches",
                "subtitle": "Practical notes on digital services, performance, and content for teams serving the region.",
                "primary_cta": {"label": "Explore products", "href": "/products/", "style": "secondary"},
                "secondary_cta": {"label": "Start a conversation", "href": "/contact/", "style": "white"},
                    },
                )
            ],
            **DEFAULT_BLOG_SECTION,
            cta=DEFAULT_HOME_CONTENT["cta"],
        )
        self._created(created, "blog")

        # ── Blog post pages (children of Blog — each has /blog/<slug>/) ────
        # One BlogPostPage per seeded post: same slug as the grid card so the
        # links resolve, plus real body content for the detail page.
        for post in DEFAULT_BLOG_POSTS:
            slug = post.get("slug")
            if not slug:
                continue
            post_page, post_created = self._get_or_create_child(
                blog,
                BlogPostPage,
                slug=slug,
                title=post.get("title", ""),
                category=post.get("category", ""),
                post_date=post.get("date") or None,
                read_time=post.get("read_time", ""),
                excerpt=post.get("excerpt", ""),
                seo_title=post.get("seo_title", ""),
                search_description=post.get("search_description", ""),
                hero_screenshot_url=post.get("hero_screenshot_url", ""),

                body=DEFAULT_BLOG_POST_BODIES.get(slug, ""),
                variants=DEFAULT_BLOG_POST_VARIANTS.get(slug, []),
                snippets=DEFAULT_BLOG_POST_SNIPPETS.get(slug, []),
                hero=[
                    (
                        "hero",
                        {
                            "title": post.get("title", ""),
                            "subtitle": post.get("excerpt", ""),
                            "primary_cta": {"label": "Back to Blog", "href": "/blog/", "style": "secondary"},
                            "secondary_cta": {"label": "Contact Us", "href": "/contact/", "style": "white"},
                        },
                    )
                ],
                cta=DEFAULT_HOME_CONTENT["cta"],
            )
            self._created(post_created, f"blog-post:{slug}")

        # ── Pricing (dedicated page with its own tiers + faq) ─────────────
        pricing, created = self._get_or_create_child(
            home,
            PricingPage,
            title="Pricing",
            slug="pricing",
            hero=[
                (
                    "hero",
                    {
                        "title": "What a seat, a table and a season cost",
                        "subtitle": "Tickets, tables and the season pass. The tools are priced per plan on their own catalogue pages.",
                        "primary_cta": {"label": "See the tools", "href": "/products/", "style": "secondary"},
                        "secondary_cta": {"label": "Contact Sales", "href": "/contact/", "style": "white"},
                    },
                )
            ],
            # Tickets, tables and the season pass are the platform price
            # sheet. Tool plans live on their own catalogue pages
            # (get_product_pricing), not here. The generic FAQ moved to the
            # dedicated /faq/ page — no FAQ seeded here.
            pricing=DEFAULT_ABOUT_SECTIONS["pricing"],
            cta=DEFAULT_HOME_CONTENT["cta"],
        )
        self._created(created, "pricing")

        # ── Features (full document, like About) ────────────────────────
        features, created = self._get_or_create_child(
            home,
            FeaturesPage,
            title="Features",
            slug="features",
            hero=[
                (
                    "hero",
                    {
                        # + Astro accent "documents"
                        "title": "What the platform includes",
                        "subtitle": "Courses, enrolment, progress, the CMS, the assistant and both render roads — one stack, documented.",
                        "primary_cta": {"label": "See the products", "href": "/products/", "style": "secondary"},
                        "secondary_cta": {"label": "Get Started", "href": "/contact/", "style": "white"},
                    },
                )
            ],
            body=(
                "<p>A learning platform is a content system and an application at once. Below is what ships in the box: the catalogue, the CMS, the rendering contract and the assistant.</p>"
                "<p>Nothing here is a mock: pages, courses and fragments render from Wagtail content on both the Django and the Astro roads.</p>"
                "<p>If you only need one piece — the CMS, the catalogue or the hosted edition — that works too.</p>"
            ),
            **DEFAULT_ABOUT_SECTIONS,
        )
        self._created(created, "features")

        # ── Brand (identity system, page + product-tooltip modal) ─────────
        # A real Wagtail page (BrandPage) so editors can toggle display_mode
        # (page / modal / both) in the admin. The identity boards themselves
        # are derived from the catalog + BRAND_SPEC — they can never drift.
        brand, created = self._get_or_create_child(
            home,
            BrandPage,
            title="Brand",
            slug="brand",
            display_mode="both",
            hero=[
                (
                    "hero",
                    {
                        # + Astro accent "four marks"
                        "title": "One family, four marks",
                        "subtitle": "Four awards, four boards: each carries its own constructed mark — a symbol built from what it does, not a generic glyph. Same system, four distinct identities.",
                        "primary_cta": {"label": "See the products", "href": "/products/", "style": "secondary"},
                        "secondary_cta": {"label": "Pricing", "href": "/pricing/", "style": "white"},
                    },
                )
            ],
            cta=DEFAULT_HOME_CONTENT["cta"],
        )
        self._created(created, "brand")

        # ── Projects merged into Products ─────────────────────────────
        # The Projects page was folded into the Products catalog: the product
        # cards ARE the repo project grid (the separate project grid seed was
        # removed) and the legacy /projects/ URL permanently redirects
        # (apps/handlers/urls.py). The ProjectsPage model was removed by
        # migration 0012 so there is nothing to clean up here.

        # ── Contact ─────────────────────────────────────────────────────
        contact, created = self._get_or_create_child(
            home,
            ContactPage,
            title="Contact",
            slug="contact",
            hero=[
                (
                    "hero",
                    {
                        "title": "Get in Touch",
                        "subtitle": "We'd love to hear from you. Reach out any time.",
                    },
                )
            ],
            contact=[
                (
                    "contact",
                    {
                        "title": "We'd love to hear from you",
                        "description": "Send us a message and we'll respond within 24 hours.",
                        "methods": [
                            {
                                "method_type": "email",
                                "label": "Email",
                                "value": "operit.softwares@gmail.com",
                                "href": "mailto:operit.softwares@gmail.com",
                            },
                            {
                                "method_type": "phone",
                                "label": "Phone",
                                "value": "+1 (555) 010-2030",
                                "href": "tel:+15550102030",
                            },
                            {
                                "method_type": "address",
                                "label": "Address",
                                "value": "123 Fusion Lane, Suite 400",
                            },
                            {
                                "method_type": "hours",
                                "label": "Working Hours",
                                "value": "Mon – Fri, 9:00 – 18:00",
                            },
                        ],
                        "form_title": "Send us a message",
                        "form_description": "Fill out the form and our team will get back to you.",
                        "topics": [
                            "Attend an event",
                            "Run an event with us",
                            "Award night",
                            "Book a tool",
                            "Sponsorship",
                            "Speak at an event",
                            "Press and articles",
                            "Partnership",
                        ],

                    },
                )
            ],
            cta=[
                (
                    "cta",
                    {
                        "title": "Prefer email?",
                        "subtitle": "Write to operit.softwares@gmail.com and we'll reply within a day.",
                        "primary_cta": {"label": "Send an Email", "href": "mailto:operit.softwares@gmail.com", "style": "white"},
                    },
                )
            ],
        )
        self._created(created, "contact")

        # ── FAQ ─────────────────────────────────────────────────────────
        faq, created = self._get_or_create_child(
            home,
            FaqPage,
            title="FAQ",
            slug="faq",
            **EVENTS_FAQ_CONTENT,
            faq=DEFAULT_FAQ_SECTIONS["faq"],
        )
        self._created(created, "faq")

        # ── Privacy ─────────────────────────────────────────────────────
        privacy, created = self._get_or_create_child(
            home,
            PrivacyPage,
            title="Privacy Policy",
            slug="privacy",
            body=(
                "<p>This privacy policy explains how Custom Platforms collects, uses, "
                "and protects your information. We keep data collection minimal "
                "by design: this site is a static-first document, not a data "
                "platform.</p>"
                "<h3>What we collect</h3>"
                "<p>Contact form submissions (name, email, message), account "
                "details for authenticated features, and anonymous usage "
                "patterns. We never sell your personal information to third "
                "parties.</p>"
                "<h3>How we use it</h3>"
                "<p>To respond to inquiries, deliver requested services, "
                "personalize your experience, and improve the platform.</p>"
                "<h3>Cookies and consent</h3>"
                "<p>We only use <strong>essential cookies</strong>: a theme "
                "preference and sign-in state. No tracking, no ads, "
                "no third-party cookies. The cookie banner on first visit asks "
                "for consent; your choice (Accept or Deny) is stored locally in "
                "your browser, and no non-essential cookie is ever set without "
                "it.</p>"
                "<p>When you accept, no additional data is collected — consent "
                "only permits the same essential cookies. When you deny, the "
                "site works identically, minus the persisted theme "
                "preference.</p>"
                "<h3>Your rights</h3>"
                "<p>You can request a copy or deletion of your data at any time "
                "by contacting us, and you can withdraw cookie consent at any "
                "time by clearing your browser storage.</p>"
            ),
        )
        self._created(created, "privacy")

        # ── Shop (the ecomm storefront) ────────────────────────────────
        shop, created = self._get_or_create_child(
            home,
            ShopPage,
            title="Shop",
            slug="shop",
            hero=[
                (
                    "hero",
                    {
                        "title": "Buy the products",
                        "subtitle": "One catalog, one cart — every price here is the price the cart charges.",
                        "primary_cta": {"label": "Open your cart", "href": "/components/ecomm/", "style": "secondary"},
                    },
                )
            ],
            body=(
                "<p>The storefront for everything shipped from this monorepo. "
                "Add products to your cart, check out, and your order is "
                "captured as pending — payment is completed separately.</p>"
            ),
            cta=DEFAULT_HOME_CONTENT["cta"],
        )
        self._created(created, "shop")

        # ── Site settings (brand + footer copy) ─────────────────────────
        # Empty fields (or --force) get the platform defaults; editor values
        # otherwise win.
        try:
            from wagtail.models import Site as WagtailSite

            from apps.content.models.settings import SiteSettings

            wsite = WagtailSite.objects.first()
            if wsite is not None:
                if not wsite.site_name:
                    wsite.site_name = "Custom Platforms"
                    wsite.save(update_fields=["site_name"])
                site_settings = SiteSettings.for_site(wsite)
                brand_defaults = {
                    "site_tagline": "Business events, awards and articles",
                    "footer_description": (
                        "Custom Platforms runs business events: conferences, webinars "
                        "and award nights across the Gulf, Levant and North Africa — "
                        "and publishes the articles that carry the ideas past the day."
                    ),
                    "footer_email": "hello@custom-platform",
                    "nav_cta_label": "Talk to us",
                    "nav_cta_url": "/contact/",
                    "currency": "USD",
                }
                changed = False
                for field, value in brand_defaults.items():
                    if self.force or not getattr(site_settings, field):
                        setattr(site_settings, field, value)
                        changed = True
                if changed:
                    site_settings.save()
                    self.stdout.write("Seeded site settings (brand + footer)")
        except Exception as exc:  # pragma: no cover - settings are cosmetic
            self.stdout.write(f"Site settings not seeded: {exc}")

        # ── Social links (Wagtail snippets) ─────────────────────────
        # Seeded idempotently: existing links are left untouched unless the
        # URL differs from the seed (then the seed wins — the mammhoud handles
        # are the canonical identity).
        try:
            from apps.content.models.settings import SocialLink

            default_links = [
                {"platform": "github", "label": "GitHub", "url": "https://github.com/mammhoud"},
                {"platform": "linkedin", "label": "LinkedIn", "url": "https://linkedin.com/in/mammhoud"},
                {"platform": "facebook", "label": "Facebook", "url": "https://facebook.com/mammhoud"},
                {"platform": "twitter", "label": "X / Twitter", "url": "https://x.com/mammhoud", "is_active": False},
            ]
            for i, link in enumerate(default_links):
                obj, _ = SocialLink.objects.get_or_create(
                    platform=link["platform"],
                    defaults={**link, "sort_order": i},
                )
                if obj.url != link["url"]:
                    obj.url = link["url"]
                    obj.sort_order = i
                    obj.save()
        except Exception as exc:
            logger.exception("Social links seed failed")
            raise CommandError("Unable to seed social links") from exc

        self._seed_wagtail_locales()
        self._seed_site_languages()
        self._seed_page_translations()
        self._seed_product_snippets()
        self.stdout.write(self.style.SUCCESS("✅ Landing pages seeded."))

    def _seed_wagtail_locales(self):
        """Ensure every configured content language has a Wagtail Locale row.

        Custom Platforms Landing keeps one canonical page tree plus partial editorial
        overlays, but Wagtail still needs native Locale records for the admin
        language picker, translation workflows, and future page translations.
        This is additive and idempotent: it never changes existing locale rows.
        """
        from django.conf import settings

        language_codes = [code for code, _label in settings.LANGUAGES]
        with transaction.atomic():
            for code in language_codes:
                locale, created = Locale.objects.get_or_create(language_code=code)
                if created:
                    self.stdout.write(self.style.SUCCESS(f"Seeded Wagtail locale {code}."))

    def _seed_site_languages(self):
        """Create/update the seeded ``SiteLanguage`` catalog idempotently.

        Existing rows keep their editor changes unless ``--force`` is passed
        (then active/order are refreshed). New languages added to
        ``DEFAULT_SITE_LANGUAGES`` are created; languages removed from the
        default list are left untouched (editors may re-enable them later).
        """
        from apps.content.models.languages import SiteLanguage

        try:
            for entry in DEFAULT_SITE_LANGUAGES:
                code = entry["code"]
                language, created = SiteLanguage.objects.get_or_create(
                    code=code,
                    defaults=entry,
                )
                if not created and self.force:
                    changed = False
                    for field in ("name", "native_name", "direction", "flag"):
                        if getattr(language, field) != entry[field]:
                            setattr(language, field, entry[field])
                            changed = True
                    if language.is_active != entry["is_active"] or language.sort_order != entry["sort_order"]:
                        language.is_active = entry["is_active"]
                        language.sort_order = entry["sort_order"]
                        changed = True
                    if changed:
                        language.save(update_fields=["name", "native_name", "direction", "flag", "is_active", "sort_order"])
                if created:
                    self.stdout.write(self.style.SUCCESS(f"Seeded language {code} ({entry['name']})."))
        except Exception as exc:
            logger.exception("Site language seed failed")
            raise CommandError("Unable to seed site languages") from exc

    def _seed_page_translations(self):
        """Create/update the seeded editorial overlays for every language.

        The map is keyed by page slug then language code; each payload is a
        partial overlay, so untranslated fields keep falling back to the
        canonical Wagtail content through the page-API merge.
        """
        for slug, values in DEFAULT_PAGE_TRANSLATIONS.items():
            landing_root = HomePage.objects.first()
            page = (
                landing_root.get_descendants(inclusive=True).live().filter(slug=slug).first()
                if landing_root is not None
                else Page.objects.live().filter(slug=slug).first()
            )
            if page is None:
                continue
            # English records are useful as an explicit editorial source; they
            # stay empty until an editor adds an override. Creating them here
            # also keeps the API's ``translation_source == "model"`` contract
            # for lang=en (the base seed always created en + the overlay
            # languages; the multi-language refactor must keep the en rows).
            PageTranslation.objects.get_or_create(page=page, language="en")
            for language, payload in values.items():
                if not payload:
                    continue
                translation, created = PageTranslation.objects.get_or_create(
                    page=page,
                    language=language,
                    defaults=payload,
                )
                if not created:
                    changed = False
                    for field in ("title", "search_description", "body", "content"):
                        seeded = payload.get(field, {} if field == "content" else "")
                        if self.force or not getattr(translation, field):
                            setattr(translation, field, seeded)
                            changed = True
                    if changed:
                        translation.save(update_fields=["title", "search_description", "body", "content", "updated_at"])

    def _seed_product_snippets(self):
        """Create/update the editor-managed ``Product`` snippet catalog.

        Each seeded ``ProductPage`` gets a matching catalog snippet (the
        catalog-of-record for language filtering + unified-currency pricing).
        The English record carries the full identity from the product page;
        language variants (currently Arabic) reuse the page title so the
        language filter has real, non-duplicated rows to show. Idempotent:
        existing rows keep editor changes unless ``--force`` refreshes the
        seeded fields.
        """
        from apps.content.models.products import Product

        # Retire the catalog rows of products this seed no longer ships,
        # including their language variants, together with their pages.
        retired_snippet_slugs = [
            f"{slug}{suffix}"
            for slug in RETIRED_PRODUCT_SLUGS
            for suffix in ("", "-ar")
        ]
        removed, _ = Product.objects.filter(slug__in=retired_snippet_slugs).delete()
        if removed:
            self.stdout.write(f"Removed retired product snippets: {removed}")

        # Catalog snippet prices — the dummy brand catalogue. Debrief is the
        # free tier (0.00), so the catalogue exercises both priced and free
        # products on every surface that reads ``is_free``.
        base_price_by_slug = {
            "signalroom": "29.00",
            "runbook": "19.00",
            "seatmap": "24.00",
            "debrief": "0.00",
        }
        try:
            for slug, product in DEFAULT_PRODUCT_PAGES.items():
                title = product.get("title", slug.replace("-", " ").title())
                category = product.get("category", "application")
                if category not in ("application", "platform", "library"):
                    category = "application"
                version = product.get("version", "")
                defaults = {
                    "title": title,
                    "short_description": product.get("tagline", ""),
                    "description": product.get("body", ""),
                    "category": category,
                    "language": "en",
                    "price": base_price_by_slug.get(slug, "0.00"),
                    "version": version,
                    "status": "development" if "beta" in version.lower() else "live",
                    "is_published": True,
                    "is_featured": slug == "signalroom",
                }
                item, created = Product.objects.get_or_create(slug=slug, defaults=defaults)
                if not created and self.force:
                    changed = False
                    for field, value in defaults.items():
                        if getattr(item, field) != value:
                            setattr(item, field, value)
                            changed = True
                    if changed:
                        item.save(update_fields=list(defaults.keys()) + ["updated_at"])
                if created:
                    self.stdout.write(self.style.SUCCESS(f"Seeded product snippet {slug} (en)."))
                # Arabic variant — title is the only language-specific field;
                # everything else falls back to the English record via the API.
                ar_title = self._product_title_ar(slug, title)
                if ar_title and ar_title != title:
                    ar_defaults = {
                        **defaults,
                        "title": ar_title,
                        "language": "ar",
                        "slug": f"{slug}-ar",
                        # Arabic rows link to the canonical English product page.
                        "detail_slug": slug,
                    }
                    ar_item, ar_created = Product.objects.get_or_create(
                        slug=ar_defaults["slug"], defaults=ar_defaults
                    )
                    if ar_created:
                        self.stdout.write(self.style.SUCCESS(f"Seeded product snippet {slug} (ar)."))
        except Exception as exc:
            logger.exception("Product snippet seed failed")
            raise CommandError("Unable to seed product snippets") from exc

    @staticmethod
    def _product_title_ar(slug: str, en_title: str) -> str:
        """Arabic catalog title for a seeded product (fallback keeps English)."""
        return {
            "signalroom": "غرفة الإشارة",
            "runbook": "دليل التنفيذ",
            "seatmap": "خريطة الجلوس",
            "debrief": "الملخص",
        }.get(slug, en_title)

    # ── Helpers ─────────────────────────────────────────────────────
    def _get_or_create_child(self, parent, model, **fields):
        """Idempotently create a treebeard page under ``parent``.

        Treebeard nodes cannot be created with ``Model.objects.get_or_create``
        (``save()`` runs ``full_clean`` before ``path``/``depth`` are set), so
        we look up by slug first and otherwise use ``parent.add_child``.

        If the page already exists, only *empty* content fields are backfilled
        from the seed values — editor changes to non-empty fields are never
        clobbered. This also refreshes pages whose fields were added by a
        later migration (e.g. Products upgraded to a full document).
        """
        slug = fields["slug"]
        # Scope the lookup to this exact parent. A depth-only lookup can find
        # an identically-slugged page elsewhere in a fresh test tree, then
        # still attempt to add a duplicate child under the current parent.
        existing_node = parent.get_children().filter(slug=slug).first()
        if existing_node is not None:
            existing = existing_node.specific
            if not isinstance(existing, model):
                # Wagtail's migration fixture can leave a generic Page at the
                # exact slug we now own. Keep it temporarily as a Treebeard
                # sibling while allocating the concrete landing node; deleting
                # the only child first makes older Treebeard releases call
                # _inc_path() on None. The cleanup below removes this renamed
                # placeholder after the concrete page exists.
                placeholder_slug = f"{slug}-placeholder"
                existing_node.slug = placeholder_slug
                existing_node.save(update_fields=["slug"])
            else:
                self._backfill_empty_fields(existing, fields)
                return existing, False
        page = model(**fields)
        parent.add_child(instance=page)
        # If a generic placeholder occupied this exact parent/slug, remove it
        # after the concrete sibling has been allocated safely.
        if existing_node is not None and not isinstance(existing_node.specific, model):
            existing_node.delete()
        return page, True

    def _refresh_product(self, slug):
        """Refresh only a product's release metadata and preview gallery.

        Gallery captures are deployment metadata, but the rest of a product
        page is editor-owned content. This deliberately avoids ``--force`` so
        a media refresh cannot overwrite a curated hero, body, pricing, FAQ,
        or CTA. The resulting revision is published for the live API.
        """
        product = DEFAULT_PRODUCT_PAGES.get(slug)
        if product is None:
            raise CommandError(f"Unknown seeded product: {slug}")

        products_page = ProductsPage.objects.first()
        existing = (
            products_page.get_children().filter(slug=slug).first()
            if products_page is not None
            else None
        )
        if existing is None or not isinstance(existing.specific, ProductPage):
            raise CommandError(
                f"ProductPage with slug '{slug}' does not exist; run seed_pages first."
            )
        existing = existing.specific

        field = ProductPage._meta.get_field("editions")
        raw_editions = json.loads(field.value_to_string(existing))
        gallery_field = ProductPage._meta.get_field("gallery")
        raw_gallery = json.loads(gallery_field.value_to_string(existing))
        seeded_gallery = product.get("gallery", [])

        def normalize_gallery(value):
            """Compare seed tuple syntax with Wagtail's persisted block JSON."""
            normalized = []
            for block in value:
                if isinstance(block, (list, tuple)):
                    block_type, block_value = block
                else:
                    block_type = block.get("type")
                    block_value = block.get("value", {})
                block_value = dict(block_value or {})
                items = []
                for item in block_value.get("items", []):
                    if isinstance(item, dict) and item.get("type") == "item":
                        item = item.get("value", {})
                    items.append(item)
                block_value["items"] = items
                normalized.append({"type": block_type, "value": block_value})
            return normalized

        seeded_editions = {
            str(edition.get("name", "")).casefold(): edition
            for block_type, section in product.get("editions", [])
            if block_type == "editions"
            for edition in section.get("editions", [])
        }
        changed = existing.version != product.get("version", "")
        existing.version = product.get("version", "")
        if normalize_gallery(raw_gallery) != normalize_gallery(seeded_gallery):
            raw_gallery = seeded_gallery
            changed = True

        for block in raw_editions:
            if block.get("type") != "editions":
                continue
            for wrapped in block.get("value", {}).get("editions", []):
                value = wrapped.get("value", {})
                seeded = seeded_editions.get(str(value.get("name", "")).casefold())
                if seeded is None:
                    continue
                preview_images = seeded.get("preview_images", [])
                if value.get("preview_images", []) != preview_images:
                    value["preview_images"] = preview_images
                    changed = True

        # Legacy snippets are forbidden by ProductPage.clean(); clear any
        # stale row before the refresh save runs full_clean().
        if existing.snippets:
            existing.snippets = []
            changed = True

        if changed:
            existing.editions = raw_editions
            existing.gallery = raw_gallery
            existing.save()
            existing.save_revision().publish()
            self.stdout.write(self.style.SUCCESS(f"Refreshed and published product: {slug}"))
        else:
            self.stdout.write(f"Product already current: {slug}")

    def _backfill_empty_fields(self, existing, fields):
        """Apply seed values to an existing page's content fields.

        Without ``--force`` only *empty* fields are set (editor changes to
        non-empty fields are preserved and content added by later migrations
        is backfilled). With ``--force`` every content field is overwritten,
        refreshing pages that hold content from an older seed revision.
        """
        changed = False
        for name, value in fields.items():
            if name == "slug":
                continue  # slugs anchor the tree; never rewritten
            # Titles are only rewritten for ProductPage (the catalog rename
            # path); every other page keeps its title even under --force so
            # editor-customized About/Blog titles are never clobbered.
            if name == "title" and not isinstance(existing, ProductPage):
                continue
            current = getattr(existing, name, None)
            # StreamFields/RichTextFields are falsy when empty.
            if self.force or (not current and value):
                setattr(existing, name, value)
                changed = True
        # ProductPage.clean() forbids non-empty ``snippets`` (code sections
        # are authored only on blog posts) and the page API strips them from
        # product payloads, but older seed revisions persisted snippet blocks
        # into product rows. Clear that dead data whenever a product page is
        # saved so stale rows stop raising ValidationError inside
        # save() → full_clean() on every seed run.
        if isinstance(existing, ProductPage) and existing.snippets:
            existing.snippets = []
            changed = True
        if changed:
            existing.save()
        return changed

    def _created(self, created, label):
        if created:
            self.stdout.write(self.style.SUCCESS(f"Created {label} page."))
        else:
            self.stdout.write(f"{label} page already exists.")
