"""Second pass: handle() blocks, nav labels, brand boards, redirects."""
import re
from pathlib import Path

ROOT = Path("Clients/structa.cloud")
SEED = ROOT / "backend/apps/pages/management/commands/seed_pages.py"
SITE = ROOT / "backend/core/site.py"
BRAND = ROOT / "backend/apps/pages/brand_spec.py"
ASTRO_REDIRECT = ROOT / "frontend/src/pages/products/forge-pos.astro"

seed = SEED.read_text(encoding="utf-8")

# 1. Remove the block that retired the Structa service pages.
retire = re.search(
    r"\n        # Retire the software-engineering service pages\..*?\n        for page_data in \(DEFAULT_ASSISTANT_PAGE, DEFAULT_COURSES_PAGE\):",
    seed,
    re.S,
)
if retire:
    seed = seed[: retire.start()] + "\n        for page_data in (DEFAULT_ASSISTANT_PAGE, DEFAULT_COURSES_PAGE):" + seed[retire.end():]
    print("removed retire block")

# 2. Products page: identity back to the platform catalogue.
seed = seed.replace(
    '''            title="Awards",
            slug="products",
            hero=[
                (
                    "hero",
                    {
                        "title": "Awards that carry the win home",
                        "subtitle": "Cups, medals, trophies and plaques made for our conferences, webinars and award nights — engraved, boxed and delivered.",
                        "primary_cta": {"label": "See the catalogue", "href": "/products/champion-cup/#editions", "style": "secondary"},
                        "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    },
                )
            ],
            body=(
                "<p>Every award we present has to survive the journey home and still "
                "look like it mattered. Each card below leads to a reference page "
                "with sizes, materials, engraving and pricing.</p>"
                "<p>Awards are produced per event: we confirm the copy, engrave the "
                "names, and deliver boxed to the venue the week before.</p>"
            ),''',
    '''            title="Products",
            slug="products",
            hero=[
                (
                    "hero",
                    {
                        "title": "One platform, sold as products",
                        "subtitle": "The learning platform, the content system, the hosted edition and the assistant — each with its own scope, editions and pricing.",
                        "primary_cta": {"label": "See the LMS", "href": "/products/structa-lms/#editions", "style": "secondary"},
                        "secondary_cta": {"label": "Talk to us", "href": "/contact/", "style": "white"},
                    },
                )
            ],
            body=(
                "<p>Structa Cloud is one codebase with four product surfaces. Each card below "
                "leads to a reference page with its scope, editions and pricing.</p>"
                "<p>The LMS and the CMS are the core; the hosted and assistant editions add "
                "operating and editorial scope on top of the same stack.</p>"
            ),''',
)

# 3. The in-place rename that forced the catalogue to read "Awards".
seed = seed.replace(
    '''        # The catalogue moved from software products to event awards. The
        # structural title is owned by the seed (it is not editor copy), so
        # rename it in place once rather than requiring ``--force``.
        if products.title == "Awards":
            products.title = "Awards"
            products.save(update_fields=["title"])
            self.stdout.write("Renamed catalogue page: Products → Awards")''',
    '''        # Keep the structural title aligned with the platform catalogue.
        if products.title in {"Awards", "Products"}:
            products.title = "Products"
            products.save(update_fields=["title"])''',
)

# 4. Pricing + Features page heroes and body.
seed = seed.replace(
    '''                        "title": "Tickets and tables",
                        "subtitle": "Per-event prices with early-bird rates, a table rate for teams, and a season pass for the whole programme.",
                        "primary_cta": {"label": "See the calendar", "href": "/events/", "style": "secondary"},''',
    '''                        "title": "Plans and editions",
                        "subtitle": "Self-hosted, managed, or managed with a care plan. Every plan includes the LMS, the CMS and the marketing site.",
                        "primary_cta": {"label": "Compare products", "href": "/products/", "style": "secondary"},''',
)
seed = seed.replace(
    '''                        # + Astro accent "documents"
                        "title": "What is included when you attend",
                        "subtitle": "The programme, the room, the notes and the awards — everything an event needs, in one place.",
                        "primary_cta": {"label": "See the calendar", "href": "/events/", "style": "secondary"},''',
    '''                        # + Astro accent "documents"
                        "title": "What the platform includes",
                        "subtitle": "Courses, enrolment, progress, the CMS, the assistant and both render roads — one stack, documented.",
                        "primary_cta": {"label": "See the products", "href": "/products/", "style": "secondary"},''',
)
seed = seed.replace(
    '''                "<p>An event is a small operation with a lot of moving parts. Below is what we bring to each one, from the programme on the wall to the cup in the winner's hands.</p>"
                "<p>Nothing here is improvised on the day: the room, the timing, the catering, the shortlist and the engraving are settled in advance, and the notes are published afterwards.</p>"
                "<p>If you only need one piece — an award for your own ceremony, or a host for a webinar — that works too.</p>"''',
    '''                "<p>A learning platform is a content system and an application at once. Below is what ships in the box: the catalogue, the CMS, the rendering contract and the assistant.</p>"
                "<p>Nothing here is a mock: pages, courses and fragments render from Wagtail content on both the Django and the Astro roads.</p>"
                "<p>If you only need one piece — the CMS, the catalogue or the hosted edition — that works too.</p>"''',
)

# 5. About: capabilities instead of event lines.
about_pairs = [
    ('"title": "What we actually run"', '"title": "What the platform actually runs"'),
    (
        '"Four things, done properly: a conference programme worth travelling for, "\n                    "webinars that survive being recorded, an award night people enter twice, "\n                    "and the written record that keeps the ideas alive between events."',
        '"Four surfaces, done properly: a course catalogue learners can finish, a CMS "\n                    "editors can use, an assistant grounded in the catalogue, and the "\n                    "rendering contract that keeps both roads in step."',
    ),
    ('"title": "Conferences and summits"', '"title": "Course catalogue and lessons"'),
    (
        '"Single-track programmes built around one question the room actually has, with speakers who run businesses rather than talk about them."',
        '"Courses, lessons and ordering, seeded in Wagtail and rendered identically on the full HTML and fragment roads."',
    ),
    ('"title": "Webinars and online programmes"', '"title": "Enrolment and progress"'),
    (
        '"Sixty-minute working sessions, recorded and sent to registrants, with the questions answered on camera instead of in a follow-up email."',
        '"Enrolment that works signed-in or signed-out, with progress and completion records on the learner profile."',
    ),
    ('"title": "Award nights"', '"title": "Wagtail CMS and blocks"'),
    (
        '"Judged categories, a public shortlist, and a ceremony with the cups and medals ready before the winners walk up."',
        '"Page models and a StreamField block library the content team edits without a developer."',
    ),
    ('"title": "Articles that outlive the event"', '"title": "Editorial and moderation"'),
    (
        '"We write up the sessions that changed someone\'s mind, so the programme keeps working after the room empties."',
        '"Articles submitted by signed-in users land as pending records and need an editor to approve them."',
    ),
    ('"title": "Roundtables and private rooms"', '"title": "The AI assistant"'),
    (
        '"Twelve people, one table, one question, no recording — for the conversations people will not have on a stage."',
        '"Answers grounded in the published catalogue, streamed from the server, with drafts waiting for review."',
    ),
    ('"title": "Awards production"', '"title": "Deployment and support"'),
    (
        '"Cups, medals, trophies and plaques engraved per event, boxed, and delivered to the venue the week before."',
        '"Compose deployment, TLS, backups and a runbook — self-hosted or managed with a care plan."',
    ),
]
for old, new in about_pairs:
    seed = seed.replace(old, new)

SEED.write_text(seed, encoding="utf-8")

# 6. Nav labels.
site = SITE.read_text(encoding="utf-8")
site = site.replace(
    '''    # Awards catalogue — the slug stays ``products`` so every existing route,
    # card link and CMS page keeps working; only the label reads as awards.
    ("products", "Awards", True),''',
    '''    # Platform catalogue — the slug stays ``products`` so every existing
    # route, card link and CMS page keeps working.
    ("products", "Products", True),''',
)
site = site.replace('("blog", "Articles", True),', '("blog", "Blog", True),')
SITE.write_text(site, encoding="utf-8")

# 7. Brand boards for the restored product slugs.
brand = BRAND.read_text(encoding="utf-8")
entries = '''    "structa-lms": {
        "brand": "structa",
        "mark": "ribbon",
        "name": "Structa LMS",
        "role": "Courses · enrolment · progress",
        "essence": "Learning, precisely.",
        "metaphor": "An award ribbon — recognition for progress, precisely measured.",
        "construction": "A ribbon band with tails, an ascending arrow rising from the centre: progress, marked.",
        "voice": "Bricolage display for headings · Public Sans for course copy.",
        "palette": ["structa", "paper", "ink", "line", "live"],
    },
    "structa-cms": {
        "brand": "operit",
        "mark": "isometric",
        "name": "Structa CMS",
        "role": "Pages · blocks · navigation",
        "essence": "Content that holds its shape.",
        "metaphor": "An isometric stack — every block sits where the structure says it sits.",
        "construction": "Three stacked planes in axonometric projection, tied by one vertical edge.",
        "voice": "Bricolage display · Public Sans body.",
        "palette": ["operit", "paper", "ink", "line", "link"],
    },
    "structa-cloud": {
        "brand": "structa",
        "mark": "cloud",
        "name": "Structa Cloud",
        "role": "Hosted · monitored · supported",
        "essence": "The same platform, operated for you.",
        "metaphor": "A cloud that is really a stack — hosting as a layer, not a mystery.",
        "construction": "A cloud outline with the platform's ribbon cut out of its centre.",
        "voice": "Bricolage display · Public Sans body.",
        "palette": ["structa", "paper", "ink", "line", "live"],
    },
    "structa-assistant": {
        "brand": "structa",
        "mark": "spark",
        "name": "Structa Assistant",
        "role": "Grounded · streamed · reviewed",
        "essence": "An answer you can check.",
        "metaphor": "A spark inside a bracket — generation held inside a review gate.",
        "construction": "Four-point spark inside a square bracket, open on the right.",
        "voice": "JetBrains Mono for prompts · Public Sans for answers.",
        "palette": ["structa", "paper", "ink", "line", "live"],
    },
'''
brand = brand.replace("BRAND_SPEC = {\n", "BRAND_SPEC = {\n" + entries, 1)
BRAND.write_text(brand, encoding="utf-8")

# 8. Legacy Forge POS redirect now points at the catalogue index.
astro = ASTRO_REDIRECT.read_text(encoding="utf-8")
astro = astro.replace("/products/operit-pos/", "/products/")
ASTRO_REDIRECT.write_text(astro, encoding="utf-8")

print("second pass complete")
