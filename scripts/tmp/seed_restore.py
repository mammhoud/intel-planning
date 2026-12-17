"""One-shot content restoration for Clients/structa.cloud seed_pages.

Replaces whole content constants (field-for-field compatible with the seed's
creation loop) so the seeded site describes Structa Cloud (LMS + CMS +
marketing) instead of the events/awards business that was copied in.
"""
import re
import sys
from pathlib import Path

SEED = Path("Clients/structa.cloud/backend/apps/pages/management/commands/seed_pages.py")


def replace_constant(src: str, name: str, new_text: str) -> str:
    """Replace a top-level ``NAME = ...`` block, ending before the next
    top-level definition (constant, comment banner, class or decorator)."""
    start = src.index("\n" + name + " = ") + 1
    # find the next top-level line that starts a new statement
    rest = src[start:]
    pat = re.compile(r"\n(?=[A-Za-z#@])", re.M)
    depth = 0
    end = None
    i = 0
    in_str = None
    while i < len(rest):
        ch = rest[i]
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if rest.startswith(in_str, i):
                i += len(in_str)
                in_str = None
                continue
            i += 1
            continue
        if ch in "\"'":
            if rest.startswith(ch * 3, i):
                in_str = ch * 3
                i += 3
                continue
            in_str = ch
            i += 1
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
            if depth == 0:
                end = start + i + 1
                # consume to end of line
                nl = src.find("\n", end)
                end = nl if nl != -1 else len(src)
                break
        i += 1
    if end is None:
        raise SystemExit(f"could not find end of {name}")
    return src[:start] + new_text.rstrip("\n") + src[end:]


def replace_key_block(src: str, key: str, new_text: str) -> str:
    """Replace an indented ``"key": [...]`` block inside a constant."""
    marker = '\n    "%s": ' % key
    start = src.index(marker) + 1
    i = start
    depth = 0
    in_str = None
    while i < len(src):
        ch = src[i]
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if src.startswith(in_str, i):
                i += len(in_str)
                in_str = None
                continue
            i += 1
            continue
        if ch in "\"'":
            in_str = ch
            i += 1
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
            if depth == 0:
                i += 1
                # strip trailing comma, keep it
                end = i
                while end < len(src) and src[end] in ",\n ":
                    if src[end] == "\n":
                        break
                    end += 1
                return src[:start] + new_text.rstrip("\n") + src[end:]
        i += 1
    raise SystemExit(f"could not find end of key {key}")


HOME = '''DEFAULT_HOME_CONTENT = {
    "hero": [
        (
            "hero",
            {
                "badge": "structa.cloud · learning and content platform",
                # NB: the Hero renders ``title`` + ``accent`` separately (both
                # roads — Astro Hero.astro and content/blocks/hero.html), so
                # the accent word is NOT part of the stored title. Keep titles
                # free of the accent phrase.
                "title": "Own your learning, own your",
                "accent": "content",
                "subtitle": (
                    "Structa Cloud pairs a course catalogue, enrolment and learner "
                    "progress with a Wagtail CMS — one Django stack you can run on "
                    "your own infrastructure, with no per-seat lock-in."
                ),
                "primary_cta": {"label": "Browse the courses", "href": "/courses/", "style": "secondary"},
                "secondary_cta": {"label": "See the platform", "href": "/products/", "style": "white"},
                "trusted_by": "Courses · Enrolment · Progress · Content",
            },
        )
    ],
    "cta": [
        (
            "cta",
            {
                "title": "Run the whole learning business from one stack",
                "subtitle": "Publish a course, take enrolment, track progress and keep the marketing pages current — without stitching five tools together or handing your data to a vendor.",
                "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                "secondary_cta": {"label": "See the plans", "href": "/pricing/", "style": "outline"},
            },
        )
    ],
}'''

SERVICES = '''DEFAULT_SERVICES_SECTIONS = {
    "services": [
        (
            "services",
            {
                "title": "Three ways to put Structa to work",
                "description": (
                    "Run the platform yourself, have us implement it with your catalogue "
                    "and content, or keep us on call for the work that follows launch."
                ),
                "services": [
                    {
                        "icon": "M4 5h16v14H4z M4 12h16",
                        "title": "Platform implementation",
                        "description": "Structa LMS and CMS installed, themed and connected to your enrolment, email and payment providers.",
                        "deliverables": ["Django + Wagtail deployment", "Course catalogue and enrolment", "Brand theme and components", "Admin and permission setup"],
                        "cta_label": "See the platform",
                        "cta_href": "/products/",
                    },
                    {
                        "icon": "M13 10V3L4 14h7v7l9-11h-7z",
                        "title": "Content and course migration",
                        "description": "Your pages, courses, lessons and media moved into Wagtail StreamFields with the URLs and translations intact.",
                        "deliverables": ["Page and block modelling", "Course and lesson import", "Arabic and English content", "Redirect map for old URLs"],
                        "cta_label": "Talk about migration",
                        "cta_href": "/contact/",
                    },
                    {
                        "icon": "M12 2l8 4v6c0 5-3.5 8-8 10-4.5-2-8-5-8-10V6l8-4z",
                        "title": "Care and improvements",
                        "description": "Upgrades, monitoring and the small changes that keep a learning platform useful after the launch week.",
                        "deliverables": ["Version upgrades", "Monitoring and backups", "Accessibility and performance passes", "Feature work on request"],
                        "cta_label": "See support plans",
                        "cta_href": "/pricing/",
                    },
                ],
            },
        )
    ],
    "process": [
        (
            "process",
            {
                "title": "How a Structa project runs",
                "description": (
                    "Four phases, each ending in something you can look at: a brief, "
                    "a working catalogue, a live platform, and a written handover."
                ),
                "steps": [
                    {
                        "title": "Brief",
                        "description": "We agree the audiences, the courses you sell, who edits content, and how success is measured.",
                        "deliverable": "Written brief and sitemap",
                    },
                    {
                        "title": "Build",
                        "description": "We model pages and courses in Wagtail, wire enrolment and progress, and apply your brand theme.",
                        "deliverable": "Working platform on staging",
                    },
                    {
                        "title": "Launch",
                        "description": "Content is migrated, redirects are in place, payments and email are tested, and the site goes live.",
                        "deliverable": "Live platform with migrated content",
                    },
                    {
                        "title": "Operate",
                        "description": "We hand over the admin with a written runbook, then stay on call for upgrades and improvements.",
                        "deliverable": "Runbook, training and support",
                    },
                ],
            },
        )
    ],
}'''

SERVICE_DETAIL = '''DEFAULT_SERVICE_DETAIL_PAGES = [
    {
        "title": "Software engineering",
        "slug": "software-engineering",
        "seo_title": "Software engineering for learning platforms",
        "search_description": "Django, Wagtail and Astro engineering for course catalogues, enrolment, progress tracking and content platforms.",
        "hero": [
            (
                "hero",
                {
                    "badge": "service · software engineering",
                    "title": "A platform built to be owned, not rented.",
                    "subtitle": "Django and Wagtail for the content and the learning model, Astro and HTMX for the pages — a stack your own team can read and extend.",
                    "primary_cta": {"label": "See the platform", "href": "/products/", "style": "primary"},
                    "secondary_cta": {"label": "Talk about your build", "href": "/contact/", "style": "secondary"},
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "What we build",
                    "features": [
                        {"icon": "model", "title": "Content and course models", "description": "Wagtail pages and StreamField blocks for marketing copy, courses, lessons and editorial pages."},
                        {"icon": "enrolment", "title": "Enrolment and progress", "description": "Server-rendered enrolment flows, learner progress and profile surfaces with permissions that hold on both roads."},
                        {"icon": "api", "title": "Data APIs and fragments", "description": "Explicit JSON endpoints for islands and HTMX fragments for partial updates, from one declared contract."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Start from a working platform",
                    "subtitle": "Structa Cloud ships the catalogue, the CMS and the rendering contract; the work is your content and your brand.",
                    "primary_cta": {"label": "See the plans", "href": "/pricing/", "style": "white"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "outline"},
                },
            )
        ],
        "body": (
            "<p class=\\"tag-marker\\">the stack</p>"
            "<h2>One backend, two render roads.</h2>"
            "<ul>"
            "<li>Django + Wagtail own the pages, courses and editorial workflow.</li>"
            "<li>Astro renders the marketing and catalogue pages from explicit JSON APIs.</li>"
            "<li>HTMX swaps the same server-rendered fragments without a client bundle.</li>"
            "<li>One fragment contract declares every page, option and guaranteed context key.</li>"
            "</ul>"
            "<p>Read the rendering contract in the <a href=\\"/features/\\">features page</a>.</p>"
        ),
    },
    {
        "title": "AI agents",
        "slug": "ai-agents",
        "seo_title": "AI agents for course and content teams",
        "search_description": "Assistant surfaces for courses and content: retrieval over your own catalogue, draft generation, and an approval gate before anything publishes.",
        "hero": [
            (
                "hero",
                {
                    "badge": "service · ai agents",
                    "title": "An assistant that knows your catalogue.",
                    "subtitle": "Course recommendations, content drafts and support answers grounded in your own Wagtail content — with a human approval step before anything goes live.",
                    "primary_cta": {"label": "Try the assistant", "href": "/assistant/", "style": "primary"},
                    "secondary_cta": {"label": "Talk about your use case", "href": "/contact/", "style": "secondary"},
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "How the assistant is wired",
                    "features": [
                        {"icon": "grounding", "title": "Grounded in your content", "description": "Answers and drafts retrieve from the published course and page content, not from an open-ended prompt."},
                        {"icon": "approval", "title": "Drafts stay drafts", "description": "AI-written articles and lessons are created as pending records that an authorised editor must approve."},
                        {"icon": "stream", "title": "Streamed over HTMX", "description": "Replies stream into the assistant panel as server-sent events; the browser holds no provider key."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Put the assistant to work on your catalogue",
                    "subtitle": "Start with one surface — course search, support answers or editorial drafts — and measure it before widening the scope.",
                    "primary_cta": {"label": "Try the assistant", "href": "/assistant/", "style": "white"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "outline"},
                },
            )
        ],
        "body": (
            "<p class=\\"tag-marker\\">the boundary</p>"
            "<h2>Useful, and accountable.</h2>"
            "<ul>"
            "<li>Provider SDKs and credentials stay on the server; the browser never sees a key.</li>"
            "<li>Every generated article, lesson or page section lands as an unpublished draft.</li>"
            "<li>Moderation, roles and permissions are the same ones the CMS already enforces.</li>"
            "</ul>"
            "<p>The assistant is a product surface, not a second content pipeline.</p>"
        ),
    },
    {
        "title": "Cloud engineering",
        "slug": "cloud-engineering",
        "seo_title": "Cloud engineering for the Structa stack",
        "search_description": "Docker Compose, Traefik and managed Postgres for deploying Structa Cloud to your own infrastructure or ours.",
        "hero": [
            (
                "hero",
                {
                    "badge": "service · cloud engineering",
                    "title": "Deployed where you decide.",
                    "subtitle": "Compose stacks for local and production, Traefik for routing and certificates, Postgres and Redis for data and background work.",
                    "primary_cta": {"label": "See the plans", "href": "/pricing/", "style": "primary"},
                    "secondary_cta": {"label": "Talk about hosting", "href": "/contact/", "style": "secondary"},
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "What the deployment includes",
                    "features": [
                        {"icon": "compose", "title": "Local and production parity", "description": "One base Compose file plus a local overlay, so the stack you test is the stack you ship."},
                        {"icon": "proxy", "title": "Routing and TLS", "description": "Traefik terminates TLS, routes the frontend and backend hosts, and issues certificates automatically."},
                        {"icon": "data", "title": "Postgres and Redis", "description": "Managed database and broker with migrations, backups and a documented restore path."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Move it to your own infrastructure",
                    "subtitle": "Bring the platform in-house, keep the same deploy contract, and leave with a runbook your team can follow.",
                    "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "secondary_cta": {"label": "See the platform", "href": "/products/", "style": "outline"},
                },
            )
        ],
        "body": (
            "<p class=\\"tag-marker\\">the contract</p>"
            "<h2>Named commands, no surprises.</h2>"
            "<ul>"
            "<li><code>validate-local</code> and <code>deploy-local</code> load the developer overlay.</li>"
            "<li><code>validate-production</code> and <code>deploy-production</code> use the base file and the deployment environment only.</li>"
            "<li>Neither target removes volumes, so a deploy never eats your data.</li>"
            "</ul>"
            "<p>Every command is documented in the project README.</p>"
        ),
    },
    {
        "title": "Cost optimization",
        "slug": "cost-optimization",
        "seo_title": "Cost optimization for content and learning platforms",
        "search_description": "Reduce platform cost by removing duplicate services, caching rendered fragments, and sizing the database and workers to real traffic.",
        "hero": [
            (
                "hero",
                {
                    "badge": "service · cost optimization",
                    "title": "Fewer services, smaller bills.",
                    "subtitle": "Most learning stacks pay for an LMS, a CMS, a marketing site and a search tool. Structa is one application, one database and one deploy.",
                    "primary_cta": {"label": "Compare the plans", "href": "/pricing/", "style": "primary"},
                    "secondary_cta": {"label": "Ask for a review", "href": "/contact/", "style": "secondary"},
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "Where the savings come from",
                    "features": [
                        {"icon": "consolidate", "title": "One stack", "description": "Courses, pages, editorial and the storefront share a database and a deploy, so there is no per-tool subscription."},
                        {"icon": "cache", "title": "Server rendering and caching", "description": "Fragments and JSON are cached at the boundary; the client ships ~30KB of HTMX and Alpine instead of a large bundle."},
                        {"icon": "rightsize", "title": "Right-sized workers", "description": "Background jobs run on a broker you control, with queues sized to the traffic you actually have."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Review what the stack actually costs",
                    "subtitle": "Bring the current invoice and the traffic numbers; we map them to the services you could retire.",
                    "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "secondary_cta": {"label": "See the plans", "href": "/pricing/", "style": "outline"},
                },
            )
        ],
        "body": (
            "<p class=\\"tag-marker\\">the arithmetic</p>"
            "<h2>Consolidation beats discount hunting.</h2>"
            "<ul>"
            "<li>One CMS instead of a CMS plus a page builder.</li>"
            "<li>One LMS instead of an LMS plus a separate catalogue site.</li>"
            "<li>One database and one backup policy.</li>"
            "</ul>"
            "<p>The platform is open source and self-hostable, so the floor on cost is infrastructure.</p>"
        ),
    },
    {
        "title": "Monitoring",
        "slug": "monitoring",
        "seo_title": "Monitoring and support for Structa Cloud",
        "search_description": "Uptime, error and performance monitoring for the Django, Wagtail and Astro surfaces, with alerting and a support route.",
        "hero": [
            (
                "hero",
                {
                    "badge": "service · monitoring",
                    "title": "Know before your learners do.",
                    "subtitle": "Uptime checks on the public pages and the JSON APIs, error tracking on both render roads, and alerts that reach a person.",
                    "primary_cta": {"label": "See the plans", "href": "/pricing/", "style": "primary"},
                    "secondary_cta": {"label": "Talk about support", "href": "/contact/", "style": "secondary"},
                },
            )
        ],
        "features": [
            (
                "features",
                {
                    "title": "What is watched",
                    "features": [
                        {"icon": "uptime", "title": "Public surfaces", "description": "Homepage, catalogue, course pages and the auth routes are probed on a schedule from outside the network."},
                        {"icon": "errors", "title": "Both render roads", "description": "Full HTML, HTMX fragments and JSON endpoints report errors with the route and the page slug attached."},
                        {"icon": "performance", "title": "Page and query timing", "description": "Slow fragments and expensive queries surface before they show up as abandoned enrolments."},
                    ],
                },
            )
        ],
        "cta": [
            (
                "cta",
                {
                    "title": "Put a person on the other end",
                    "subtitle": "Monitoring without a support route just tells you who to apologise to. The plans include both.",
                    "primary_cta": {"label": "See the plans", "href": "/pricing/", "style": "white"},
                    "secondary_cta": {"label": "Contact support", "href": "/contact/", "style": "outline"},
                },
            )
        ],
        "body": (
            "<p class=\\"tag-marker\\">the habit</p>"
            "<h2>Small checks, run constantly.</h2>"
            "<ul>"
            "<li>Health probes for the app, database and broker.</li>"
            "<li>Error budgets reviewed with the release cadence.</li>"
            "<li>A written incident note after anything that reaches a learner.</li>"
            "</ul>"
        ),
    },
]'''

COURSES = '''DEFAULT_COURSES_PAGE = {
    "title": "Courses",
    "slug": "courses",
    "seo_title": "Structa Cloud courses",
    "search_description": "The Structa Cloud course catalogue: practical courses on Django, Wagtail, Astro and running a learning platform you own.",
    "hero": [
        (
            "hero",
            {
                "badge": "structa academy · courses",
                "title": "Courses on the stack you actually run",
                "subtitle": "Short, practical courses for the teams building and operating Structa Cloud — content modelling, the rendering contract, deployment and support.",
                "primary_cta": {"label": "Browse the catalog", "href": "#catalog", "style": "primary"},
                "secondary_cta": {"label": "See the platform", "href": "/products/", "style": "secondary"},
            },
        )
    ],
    "cta": [
        (
            "cta",
            {
                "title": "Learn the platform by shipping on it",
                "subtitle": "Every course ends with a working change in your own copy of the site, not a certificate and a quiz.",
                "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "primary"},
            },
        )
    ],
}'''

PRODUCTS = '''DEFAULT_PRODUCT_PAGES = {
    "structa-lms": {
        "title": "Structa LMS",
        "version": "2.0",
        "logo_style": "ribbon",
        "category": "platform",
        "tagline": "The learning platform behind structa.cloud: catalogue, enrolment and progress.",
        "hero": [
            (
                "hero",
                {
                    "title": "Structa LMS",
                    "subtitle": "A course catalogue, enrolment and learner progress built on Django and Wagtail — server-rendered, permission-aware, and yours to host.",
                    "primary_cta": {"label": "See the editions", "href": "/products/structa-lms/#editions", "style": "secondary"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "trusted_by": "Catalogue · Enrolment · Progress · Profile",
                },
            )
        ],
        "body": (
            "<p>Structa LMS is the learning half of Structa Cloud: a catalogue of courses and "
            "lessons, an enrolment flow that works signed-in or signed-out, and progress the "
            "learner can see and the operator can report on.</p>"
            "<p>Courses, lessons and their editorial copy are Wagtail content, so the catalogue "
            "is edited in the same admin as the marketing pages. Nothing is locked to a vendor "
            "dashboard, and the database stays on your infrastructure.</p>"
        ),
        "tech": [
            ("tech", {"title": "Stack", "items": ["Django 5.2", "Wagtail 7.4", "django-fusion", "Postgres", "Astro + HTMX"]}),
        ],
        "editions": [
            (
                "editions",
                {
                    "eyebrow": "Editions",
                    "title": "One platform, three scopes",
                    "description": "Every edition runs the same code. The difference is how much catalogue, branding and support you need.",
                    "editions": [
                        {
                            "name": "Foundation",
                            "tagline": "For one team launching a first catalogue.",
                            "price": "Included",
                            "period": "/ with the platform",
                            "features": ["Course catalogue and detail pages", "Signed-in enrolment", "Learner progress and profile", "Wagtail content admin", "One language"],
                            "cta_label": "Start with Foundation",
                            "cta_href": "/contact/",
                            "featured": False,
                            "tier": "default",
                        },
                        {
                            "name": "Academy",
                            "tagline": "For training organisations selling several programmes.",
                            "price": "Add-on",
                            "period": "/ catalogue",
                            "offer_label": "Most requested",
                            "features": ["Multiple catalogues and cohorts", "Enrolment and checkout", "Certificates and completion records", "Arabic + English content", "Editorial moderation queue"],
                            "cta_label": "Talk about Academy",
                            "cta_href": "/contact/",
                            "featured": True,
                            "tier": "default",
                        },
                        {
                            "name": "Enterprise",
                            "tagline": "For institutions that need their own infrastructure and support.",
                            "price": "Custom",
                            "period": "/ contract",
                            "features": ["Self-hosted deployment", "SSO and role mapping", "Monitoring and support plan", "Migration from an existing LMS", "Named engineer"],
                            "cta_label": "Talk about Enterprise",
                            "cta_href": "/contact/",
                            "featured": False,
                            "tier": "outline",
                        },
                    ],
                },
            )
        ],
        "features": [
            ("features", {"title": "What the LMS owns", "features": [
                {"icon": "catalogue", "title": "Course catalogue", "description": "Courses, lessons and ordering, seeded and editable in Wagtail."},
                {"icon": "enrolment", "title": "Enrolment", "description": "Server-rendered enrolment with the same permissions on every road."},
                {"icon": "progress", "title": "Progress", "description": "Lesson completion and a learner profile that survives a browser change."},
            ]}),
        ],
        "faq": [
            ("faq", {"title": "Common questions", "items": [
                {"question": "Do learners need an account?", "answer": "Free courses can be browsed signed-out; enrolment and progress require an account, and the profile page is private to the learner."},
                {"question": "Can we migrate an existing LMS?", "answer": "Yes. Courses, lessons and enrolments are imported from a dump, with the old URLs mapped to the new routes."},
            ]}),
        ],
        "cta": [
            ("cta", {"title": "Teach on a platform you own", "subtitle": "Bring your catalogue and your brand; the enrolment, progress and admin are already built.", "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"}, "secondary_cta": {"label": "See pricing", "href": "/pricing/", "style": "outline"}}),
        ],
    },
    "structa-cms": {
        "title": "Structa CMS",
        "version": "2.0",
        "logo_style": "isometric",
        "category": "platform",
        "tagline": "Wagtail content, StreamField blocks and an editorial workflow your team can use.",
        "hero": [
            (
                "hero",
                {
                    "title": "Structa CMS",
                    "subtitle": "Every marketing page, course and article is a Wagtail page with StreamField blocks — editable without a developer and safe for both render roads.",
                    "primary_cta": {"label": "See the editions", "href": "/products/structa-cms/#editions", "style": "secondary"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "trusted_by": "Pages · Blocks · Navigation · Moderation",
                },
            )
        ],
        "body": (
            "<p>Structa CMS is the content half of the platform: Wagtail page models, a block "
            "library for heroes, features, pricing, FAQ and galleries, and a navigation model "
            "with role and schedule conditions.</p>"
            "<p>Blocks keep their StreamField contract, so a section renders the same on the "
            "full HTML road, as an HTMX fragment, and inside the Astro shell.</p>"
        ),
        "tech": [
            ("tech", {"title": "Stack", "items": ["Wagtail 7.4", "StreamField blocks", "django-fusion components", "Wagtail admin theme"]}),
        ],
        "editions": [
            (
                "editions",
                {
                    "eyebrow": "Editions",
                    "title": "Content scope, not feature gates",
                    "description": "The CMS is the same in every edition; the editions differ in how much content modelling and migration support is included.",
                    "editions": [
                        {"name": "Core", "tagline": "The page models and the block library.", "price": "Included", "period": "/ with the platform", "features": ["Page models and blocks", "Navigation model", "Admin theme", "Draft and publish workflow"], "cta_label": "Start with Core", "cta_href": "/contact/", "featured": False, "tier": "default"},
                        {"name": "Editorial", "tagline": "Adds the article workflow and moderation queue.", "price": "Add-on", "period": "/ site", "offer_label": "Most requested", "features": ["Article submissions", "Moderation queue", "Roles and permissions", "Scheduled publishing"], "cta_label": "Talk about Editorial", "cta_href": "/contact/", "featured": True, "tier": "default"},
                        {"name": "Migration", "tagline": "We model and move your existing content.", "price": "Custom", "period": "/ project", "features": ["Content inventory", "Block mapping", "Bulk import", "Redirect map"], "cta_label": "Talk about migration", "cta_href": "/contact/", "featured": False, "tier": "outline"},
                    ],
                },
            )
        ],
        "features": [
            ("features", {"title": "What the CMS owns", "features": [
                {"icon": "pages", "title": "Page models", "description": "Typed pages per surface — home, about, services, course, article — with their own fields."},
                {"icon": "blocks", "title": "Block library", "description": "Hero, features, pricing, FAQ, gallery and CTA blocks shared by both roads."},
                {"icon": "nav", "title": "Navigation", "description": "Header and footer menus with role, permission and schedule conditions."},
            ]}),
        ],
        "faq": [
            ("faq", {"title": "Common questions", "items": [
                {"question": "Can editors break the layout?", "answer": "Blocks constrain the markup; editors choose and fill blocks rather than writing HTML, and previews render the real output."},
                {"question": "Does it work with the Astro frontend?", "answer": "Yes. Pages are served as explicit JSON to Astro and as HTMX fragments from the same context builder."},
            ]}),
        ],
        "cta": [
            ("cta", {"title": "Give the content team a control room", "subtitle": "Pages, blocks, navigation and moderation in an admin that matches the frontend.", "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"}, "secondary_cta": {"label": "See pricing", "href": "/pricing/", "style": "outline"}}),
        ],
    },
    "structa-cloud": {
        "title": "Structa Cloud",
        "version": "2.0",
        "logo_style": "cloud",
        "category": "platform",
        "tagline": "The hosted packaging of Structa: LMS, CMS and marketing site in one deploy.",
        "hero": [
            (
                "hero",
                {
                    "title": "Structa Cloud",
                    "subtitle": "The same LMS and CMS, deployed and operated for you: one application, one database, one URL, with a support route attached.",
                    "primary_cta": {"label": "See the editions", "href": "/products/structa-cloud/#editions", "style": "secondary"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "trusted_by": "Hosted · Monitored · Supported",
                },
            )
        ],
        "body": (
            "<p>Structa Cloud is the hosted option: we run the platform on managed "
            "infrastructure, keep the certificates and backups current, and handle upgrades. "
            "You keep the content, the domain and the export.</p>"
            "<p>It is the same codebase as the self-hosted editions — moving between them is a "
            "deployment decision, not a migration project.</p>"
        ),
        "tech": [
            ("tech", {"title": "Operations", "items": ["Managed Postgres", "Traefik and TLS", "Backups and restore drills", "Uptime monitoring"]}),
        ],
        "editions": [
            (
                "editions",
                {
                    "eyebrow": "Editions",
                    "title": "Hosted, with the exit open",
                    "description": "Every hosted plan includes the export path, so leaving is a deploy rather than a negotiation.",
                    "editions": [
                        {"name": "Managed", "tagline": "We host and patch the platform.", "price": "Monthly", "period": "/ site", "features": ["Managed deployment", "TLS and backups", "Upgrade cadence", "Email support"], "cta_label": "Ask about Managed", "cta_href": "/contact/", "featured": False, "tier": "default"},
                        {"name": "Managed + care", "tagline": "Adds monitoring, a support window and change requests.", "price": "Monthly", "period": "/ site", "offer_label": "Most requested", "features": ["Everything in Managed", "Monitoring and alerting", "Named support route", "Monthly change requests"], "cta_label": "Ask about care", "cta_href": "/contact/", "featured": True, "tier": "default"},
                        {"name": "Self-hosted", "tagline": "Run the same stack yourself.", "price": "Licence", "period": "/ install", "features": ["Compose deployment", "Runbook and training", "Optional support", "No per-seat fee"], "cta_label": "See self-hosting", "cta_href": "/products/structa-lms/", "featured": False, "tier": "outline"},
                    ],
                },
            )
        ],
        "features": [
            ("features", {"title": "What hosting covers", "features": [
                {"icon": "deploy", "title": "Deployment", "description": "Production Compose stack, TLS, and a documented release process."},
                {"icon": "backup", "title": "Backups", "description": "Scheduled database and media backups with a tested restore."},
                {"icon": "support", "title": "Support", "description": "A named route for incidents and change requests."},
            ]}),
        ],
        "faq": [
            ("faq", {"title": "Common questions", "items": [
                {"question": "Can we move off later?", "answer": "Yes. The platform is open source and self-hostable; the export includes the database, media and the Compose files."},
                {"question": "Who owns the content?", "answer": "You do. Content lives in your Wagtail database and media storage, and the export is part of the contract."},
            ]}),
        ],
        "cta": [
            ("cta", {"title": "Host it with us, or take it in-house", "subtitle": "Same stack either way — pick the operating model that fits the team you have.", "primary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"}, "secondary_cta": {"label": "See pricing", "href": "/pricing/", "style": "outline"}}),
        ],
    },
    "structa-assistant": {
        "title": "Structa Assistant",
        "version": "1.0",
        "logo_style": "spark",
        "category": "platform",
        "tagline": "An assistant grounded in your catalogue, with drafts that need approval.",
        "hero": [
            (
                "hero",
                {
                    "title": "Structa Assistant",
                    "subtitle": "Ask about courses, content or the platform. Replies stream from the server, grounded in the published catalogue, and drafts wait for an editor.",
                    "primary_cta": {"label": "Try the assistant", "href": "/assistant/", "style": "secondary"},
                    "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    "trusted_by": "Grounded · Streamed · Reviewed",
                },
            )
        ],
        "body": (
            "<p>The assistant is a product surface: learners and editors ask questions in the "
            "panel, and the server answers from the published course and page content.</p>"
            "<p>Anything it writes — an article, a lesson outline, a page section — is created "
            "as an unpublished draft. An authorised editor approves it before it appears.</p>"
        ),
        "tech": [
            ("tech", {"title": "Wiring", "items": ["Server-side provider calls", "Grounded retrieval", "SSE streaming", "Moderation queue"]}),
        ],
        "editions": [
            (
                "editions",
                {
                    "eyebrow": "Editions",
                    "title": "Start narrow, widen once it earns it",
                    "description": "One surface at a time, measured against the questions the catalogue actually receives.",
                    "editions": [
                        {"name": "Support", "tagline": "Answers questions about courses and the platform.", "price": "Included", "period": "/ with the platform", "features": ["Catalogue-grounded answers", "Panel on every page", "Server-side keys"], "cta_label": "Start with Support", "cta_href": "/assistant/", "featured": False, "tier": "default"},
                        {"name": "Editorial", "tagline": "Drafts articles and lesson outlines for review.", "price": "Add-on", "period": "/ site", "offer_label": "Most requested", "features": ["Draft generation", "Pending-by-default records", "Approval queue", "Editor permissions"], "cta_label": "Talk about Editorial", "cta_href": "/contact/", "featured": True, "tier": "default"},
                        {"name": "Custom", "tagline": "New tools and data sources behind an approval gate.", "price": "Custom", "period": "/ project", "features": ["Custom retrieval sources", "Tool calls", "Evaluation harness", "Provider routing"], "cta_label": "Talk about Custom", "cta_href": "/contact/", "featured": False, "tier": "outline"},
                    ],
                },
            )
        ],
        "features": [
            ("features", {"title": "What it does", "features": [
                {"icon": "ask", "title": "Answer", "description": "Course and platform questions answered from published content."},
                {"icon": "draft", "title": "Draft", "description": "Articles and outlines created as pending records."},
                {"icon": "review", "title": "Review", "description": "The same moderation queue the blog already uses."},
            ]}),
        ],
        "faq": [
            ("faq", {"title": "Common questions", "items": [
                {"question": "Does it publish on its own?", "answer": "No. Generated content is forced to pending server-side and only an authorised editor can approve it."},
                {"question": "Where do the credentials live?", "answer": "On the server. The browser never holds a provider key and never calls the provider directly."},
            ]}),
        ],
        "cta": [
            ("cta", {"title": "Put the assistant on the catalogue", "subtitle": "Start with support answers, then add drafts once the answers hold up.", "primary_cta": {"label": "Try the assistant", "href": "/assistant/", "style": "white"}, "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "outline"}}),
        ],
    },
}'''

FAQ = '''DEFAULT_FAQ_SECTIONS = {
    "faq": [
        (
            "faq",
            {
                "title": "Frequently Asked Questions",
                "description": "What teams ask before they move a catalogue and a content operation onto one platform.",
                "items": [
                    {
                        "question": "What is Structa Cloud?",
                        "answer": "Structa Cloud is a learning and content platform: a course catalogue, enrolment and learner progress, plus a Wagtail CMS for the marketing pages and the editorial workflow — all one Django application.",
                    },
                    {
                        "question": "Do we have to host it with you?",
                        "answer": "No. The platform is open source and self-hostable with Docker Compose; the hosted edition is an option, not a requirement, and the export path is documented in both.",
                    },
                    {
                        "question": "Can we keep our existing content and URLs?",
                        "answer": "Yes. Pages, courses and articles are modelled as Wagtail content, the old URLs get a redirect map, and translations can be carried across.",
                    },
                    {
                        "question": "How does enrolment work?",
                        "answer": "Free courses can be browsed signed-out; enrolment and progress need an account. Paid enrolment goes through the checkout surface, and completion records sit on the learner profile.",
                    },
                    {
                        "question": "What does the AI assistant do?",
                        "answer": "It answers questions from your published catalogue and can draft articles or lesson outlines. Every draft is created as pending and needs an editor's approval before it is published.",
                    },
                    {
                        "question": "Which languages are supported?",
                        "answer": "The seed ships English and Arabic content with a language switcher, and the content model supports per-locale page trees for the other languages you enable.",
                    },
                    {
                        "question": "Can we run our own design?",
                        "answer": "Yes. The frontend and admin themes are edited in the project: design tokens, components and page blocks are all source files, not a locked template.",
                    },
                    {
                        "question": "What support is included?",
                        "answer": "The hosted plans include a support route and an upgrade cadence; self-hosted installs can add a support plan. Both come with a written runbook.",
                    },
                ],
            },
        )
    ],
}'''

ABOUT_PRICING = '''    "pricing": [
        (
            "pricing",
            {
                "eyebrow": "Plans",
                "title": "One platform, three ways to run it",
                "description": "Self-hosted, managed, or managed with a support plan. Every plan includes the LMS, the CMS and the marketing site.",
                "tiers": [
                    {
                        "name": "Self-hosted",
                        "tagline": "Run the stack on your own infrastructure.",
                        "price": "Licence",
                        "period": "/ install",
                        "features": ["LMS + CMS + marketing site", "Compose deployment", "Runbook and training", "Community support"],
                        "cta_label": "Talk about self-hosting",
                        "cta_href": "/contact/",
                        "featured": False,
                        "tier": "default",
                    },
                    {
                        "name": "Managed",
                        "tagline": "We deploy, patch and back it up.",
                        "price": "Monthly",
                        "period": "/ site",
                        "offer_label": "Most requested",
                        "features": ["Managed deployment", "TLS and backups", "Upgrade cadence", "Email support"],
                        "cta_label": "Talk about Managed",
                        "cta_href": "/contact/",
                        "featured": True,
                        "tier": "default",
                    },
                    {
                        "name": "Managed + care",
                        "tagline": "Adds monitoring and a named support route.",
                        "price": "Monthly",
                        "period": "/ site",
                        "features": ["Everything in Managed", "Monitoring and alerting", "Named support route", "Monthly change requests"],
                        "cta_label": "Talk about care",
                        "cta_href": "/contact/",
                        "featured": False,
                        "tier": "outline",
                    },
                ],
            },
        )
    ],'''


def main() -> None:
    src = SEED.read_text(encoding="utf-8")
    original = src

    for name, text in [
        ("DEFAULT_HOME_CONTENT", HOME),
        ("DEFAULT_SERVICES_SECTIONS", SERVICES),
        ("DEFAULT_SERVICE_DETAIL_PAGES", SERVICE_DETAIL),
        ("DEFAULT_COURSES_PAGE", COURSES),
        ("DEFAULT_PRODUCT_PAGES", PRODUCTS),
        ("DEFAULT_FAQ_SECTIONS", FAQ),
    ]:
        src = replace_constant(src, name, text)
    src = replace_key_block(src, "pricing", ABOUT_PRICING)

    # About: platform metrics and capabilities instead of event numbers.
    src = src.replace('"title": "A decade in the room",', '"title": "One stack, measured",')
    src = src.replace('{"value": "120", "suffix": "+", "label": "Events hosted"}', '{"value": "46", "suffix": "", "label": "Seeded pages"}')
    src = src.replace('{"value": "40", "suffix": "", "label": "Speakers a year"}', '{"value": "19", "suffix": "", "label": "Page fragments"}')
    src = src.replace('{"value": "6", "suffix": "", "label": "Cities"}', '{"value": "6", "suffix": "", "label": "Languages"}')
    src = src.replace('{"value": "8", "suffix": "", "label": "Award categories"}', '{"value": "3", "suffix": "", "label": "Platform editions"}')

    # Blog titles that still describe the retired products.
    src = src.replace('"title": "The Precis LMS content model"', '"title": "Migrating an LMS without losing content"')
    src = src.replace('"title": "The Operit data model"', '"title": "Modelling a course catalogue in Wagtail"')
    src = src.replace('"title": "The Loop block library"', '"title": "The Operit block library"')
    src = src.replace('"title": "The Structa LMS content model"', '"title": "The Structa LMS content model"')

    if src == original:
        raise SystemExit("nothing changed")
    SEED.write_text(src, encoding="utf-8")
    print("rewrote", SEED)


if __name__ == "__main__":
    main()
