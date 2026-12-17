# Sections & components — inventory, gap analysis and the add-a-section guide

> **Status:** New plan of record (2026-11-23). Supersedes nothing; complements
> [`design-system-and-shared-resources.md`](design-system-and-shared-resources.md)
> (which owns shared resources) and [`README.md`](README.md) §13 (the follow-up
> register).
> **Owner:** custom-platform product team
> **Scope:** every editable page section on both render roads, the components
> that render them, which of those a page can host today, and the exact recipe
> for adding a new section option — plus a ranked menu of sections worth adding
> for Operit POS/CRM.

---

## 1. What was checked for this document

| Check | Command | Result |
|---|---|---|
| Django config | `manage.py check` | `System check identified no issues (0 silenced).` |
| Block/template contract | `manage.py block_coverage` | `84 block declarations across 20 section types (1 data-only by design)` — all templates load |
| Page-model section matrix | `manage.py shell` introspection of every `Page` subclass `StreamField` | Table in §4.1 |
| Astro component type check | `npm run check` (`astro check`) | `129 files — 0 errors, 0 warnings, 17 hints` (hints: deprecated `node:module` `register` in `tests/loader.mjs`) |
| Astro production build | `npm run build` | 37 pages, exit 0 |
| Component usage | import grep across `frontend/src` | Table in §4.3 |
| Page render strategy | `BackendPage` grep per route | 10 backend-rendered, 17 hand-composed (7 of them redirect stubs) |

Not run: `make parity` (needs both servers up) and the full backend suite; the
targeted page tests were run in the rebrand pass recorded in README §20.

---

## 2. The one architectural fact that decides everything

There are two render roads, but only **one** section implementation:

- Astro pages that wrap `<BackendPage slug="…" />` fetch the Django content
  region (`/fragment/pages/<slug>/`) and render **the backend's** HTML. Adding a
  section there needs no Astro component at all.
- Hand-composed Astro pages build their own markup from `/apis/pages/<slug>/`
  and therefore only show the fields that page's `.astro` file explicitly
  renders.

So a new section is a **backend** change:

```
block class + Meta.template        apps/content/blocks.py
block template                     apps/content/templates/content/blocks/<name>.html
page-model field + admin panel      apps/pages/models.py
render slot in the shared region    apps/pages/templates/pages/partials/page_content.html
API registration                    SECTION_STACK_FIELDS (content/blocks.py)
                                    SECTION_ITEM_LIST_KEYS (pages/api.py)
content                             seed_pages.py + rebrand_operit / admin
gates                               block_coverage, parity, tests
```

Anything on the Astro side is optional polish. That is why the eight unused
Astro block components (§4.3) are dead weight rather than missing wiring.

---

## 3. Plan-set audit (what the plans say vs. what the tree now is)

| Plan | Still accurate | Stale after the Operit rebrand | Action |
|---|---|---|---|
| `README.md` (master) | Structure, verification contract, register §13 | Header status line still calls the product “landing shell + LMS”; §2–§12 describe the events/awards era; §20 is the only Operit entry | Retitle the status line; move event-era delivery sections under a “history” heading; keep §13/§20 live |
| `landing.md` | Two-road contract, block boundaries | “Content contract … ordinary product/prompt surfaces” still assumes the awards catalogue | Rewrite the boundary paragraph around POS/CRM pages |
| `render-flow.md` | Render-road acceptance criteria | Nothing blocking; it is road mechanics | No change |
| `webinars-accounts-language.md` | W1 IA, redirects, catalogue parity, language work | Its product premise (“webinars” as the LMS library) no longer matches the page's Operit framing; the `/webinars/` catalog is still Course rows | Add a note that the framing changed and that the LMS surface is now a legacy host until it is retired or re-scoped |
| `design-system-and-shared-resources.md` | Shared-resource inventory, two-road change rule, D1–D4 | §3 “Sections” list omits `badges`, `outcomes`, `process`, `comparison`, `editions`, `applications`, `profile`, `variants`, `snippets` | Update the section list to the 20-type registry; keep D1–D4 |

The gaps are documentation drift, not code drift: `block_coverage` and
`astro check` both pass, so the contract is healthy even where the prose is old.

---

## 4. Inventory

### 4.1 Page-model section support (measured)

Every `StreamField` on every page model, in declaration order:

| Page model | Route | Sections it can host |
|---|---|---|
| `HomePage` | `/` | `hero`, `outcomes`, `blog`, `cta` |
| `AboutPage` | `/about/` | `hero`, `stats`, `features`, `testimonials`, `badges`, `pricing`, `faq`, `cta` |
| `TeamPage` | `/about/team/` | `hero`, `team`, `cta` |
| `FounderPage` | `/about/founder/` | `hero`, `tech`, `features`, `cta` |
| `StartupPage` | `/about/startup/` | `hero`, `process`, `stats`, `cta` |
| `ServicesPage` | `/services/` | `hero`, `services`, `process`, `features`, `cta` |
| `PricingPage` | `/pricing/` | `hero`, `pricing`, `faq`, `cta` |
| `FeaturesPage` | `/features/` → `/services/benefits/`, `/assistant/`, `/webinars/`, `/conferences/`, `/award-nights/` | `hero`, `stats`, `features`, `testimonials`, `badges`, `pricing`, `faq`, `cta` |
| `ProductsPage` | `/products/` (retired) | `hero`, `stats`, `features`, `testimonials`, `badges`, `pricing`, `faq`, `projects`, `cta` |
| `ProductPage` | `/products/<slug>/` (retired) | `hero`, `tech`, `editions`, `snippets`, `comparison`, `applications`, `features`, `gallery`, `profile`, `faq`, `cta` |
| `BlogPage` | `/blog/` | `hero`, `blog`, `cta` |
| `BlogPostPage` | `/blog/<slug>/` | `hero`, `variants`, `snippets`, `cta` |
| `BrandPage` | `/brand/` | `hero`, `palette_overrides`, `cta` |
| `ContactPage` | `/contact/` | `hero`, `contact`, `cta` |
| `FaqPage` | `/faq/` | `hero`, `faq`, `cta` |
| `PrivacyPage` | `/privacy/` | `hero`, `cta` (body is a `RichTextField`) |
| `ShopPage` | `/shop/` (retired) | `hero`, `cta` |
| `PhasePage` / `PromptPage` | retired | `hero`, `cta` |

Consequences worth naming:

- The **only** pages with the full marketing stack are About, Features and the
  retired Products page. Pricing has no stats/features/testimonials; Services
  has no stats/testimonials/pricing/faq; Home has no stats/features/pricing/faq.
- `testimonials`, `badges`, `pricing`, `faq`, `stats` are **model-level
  decisions**, not editor choices. “Add a testimonial section to /pricing/” is
  a migration, not a content edit.
- `SectionStackMixin` (`models.py:101`) already bundles the six marketing
  sections + panels; extending it is the cheapest way to widen a page.

### 4.2 Section types and their render templates

`content/blocks.py` declares 84 block classes across 20 registered section
types. Every section has a Django template under
`apps/content/templates/content/blocks/`; `block_coverage` fails if one is
missing or if `SECTION_ITEM_LIST_KEYS` names a block that no longer exists.

`section` → items key flattened by `/apis/pages/<slug>/`:

| Section block | Items key | Template |
|---|---|---|
| `stats` | `stats` | `stats.html` |
| `features` | `features` | `features.html` |
| `testimonials` | `testimonials` | `testimonials.html` |
| `badges` | — (block-level) | `badges.html` |
| `pricing` | — (block-level, keeps `tiers`) | `pricing.html` |
| `faq` | `items` | `faq.html` |
| `services` | `services` | `services.html` |
| `process` | `steps` | `process.html` |
| `blog` | `posts` | `blog.html` |
| `tech` | `items` | `tech_stack.html` |
| `editions` | `editions` | `editions.html` |
| `snippets` | `snippets` | `snippets.html` |
| `team` | `members` | `team.html` |
| `comparison` | — | `feature_comparison.html` |
| `applications` | — | `applications.html` |
| `gallery` | — | `media_gallery.html` |
| `outcomes` | — | `outcomes.html` |
| `projects` | — | `project.html` |
| `profile` | — | `product_profile.html` |
| `variants` | — | `post_variant.html` |

Non-section blocks (hero, cta, contact, edition, feature, stat, testimonial,
faq_item, link, button, social_link, product_logo, …) render inside the above.

### 4.3 Astro components: used vs. dead

Components referenced anywhere in `frontend/src`:

`CTA` (6), `Hero` (5), `Pricing` (3), `Timeline`, `Stats`,
`OutcomeFramework`, `NewsletterSubscribe`, `ContactForm`, `AssistantPanel` (1 each).

Declared but **imported by nothing** (eight files):

| Dead component | Note |
|---|---|
| `blocks/BlogPreview.astro` | superseded by the backend `blog.html` section |
| `blocks/EventCard.astro` | events era |
| `blocks/EventCheckout.astro` | events era |
| `blocks/FAQ.astro` | backend `faq.html` owns it |
| `blocks/Features.astro` | backend `features.html` owns it |
| `blocks/Gallery.astro` | backend `media_gallery.html` owns it |
| `blocks/TeamSection.astro` | backend `team.html` owns it |
| `blocks/Testimonials.astro` | backend `testimonials.html` owns it (and still carries the fictional “Sarah Mitchell / EduStart” quote) |

These are safe deletions once nothing imports them — but each deletion should
come with a note in the design plan, because they are the only Astro-side
reference implementations of those sections.

`ui/` components are all live (header/footer/modal/theme/consent/etc.);
`ui/PreviewMock.astro`, `ui/StackLinks.astro` and `ui/ProductGrid.astro` only
matter to the retired catalogue and can follow it out.

### 4.4 Page render strategy (which pages inherit a new section)

Backend-rendered (get new sections for free): `/about/`, `/about/team/`,
`/about/founder/`, `/about/startup/`, `/blog/`, `/faq/`, `/pricing/`,
`/privacy/`, `/services/`, `/services/benefits/`.

Hand-composed: `/` (`index.astro`), `/assistant/`, `/brand/`, `/contact/`,
`/blog/<slug>/`, `/webinars/`, `/webinars/<slug>/`, `/shop/`, plus the redirect
stubs (`/features/`, `/products/`, `/projects/`, `/conferences/`,
`/award-nights/`, `/events/`, `/learning/`).

A section added to `ContactPage`, `BlogPostPage`, `BrandPage`, `HomePage` or
`FeaturesPage`-as-`/webinars/` will render on the Django road and **not** on the
Astro road unless the hand-composed page is updated or converted to
`BackendPage`. That is the single biggest parity trap in this plan.

---

## 5. Gap analysis

### 5.1 Available today with zero code

| Want | Where it already works |
|---|---|
| Add/remove stats, features, testimonials, badges, pricing, FAQ | About, Features, (retired) Products |
| Rewrite a hero / CTA on any page | every page model |
| Add packages to a page | Pricing page `pricing`, Features page `pricing` |
| Add a demo form with package intent | Contact page `contact` |
| Add an FAQ to pricing | Pricing page `faq` |
| Add onboarding steps | Services `process`, Startup `process` |
| Add team / tech / comparison / gallery | Team, Founder+Product, Product, Product |

### 5.2 Blocked by a page-model field (migration-sized, no new block needed)

| Want | Needs |
|---|---|
| Testimonials or badges on `/pricing/` | add fields to `PricingPage` |
| Stats + testimonials + FAQ on `/services/` | add fields to `ServicesPage` |
| Stats/features/pricing on `/` | add fields to `HomePage` (or a `sections` stack) |
| Packages on `/` | `pricing` on `HomePage` |
| Comparison on a landing page | `comparison` is `ProductPage` only |
| Gallery on a landing page | `gallery` is `ProductPage` only |
| Blog teaser on `/webinars/` | `blog` on `FeaturesPage` |

### 5.3 No block exists yet (real new work)

Sections Operit needs that have no block today: integrations grid, POS/CRM
screens walkthrough, migration/import explainer, ROI/payback calculator as a
section (only exists as JS inside the home outcome framework), logo/trust band
with named businesses (distinct from `badges`, which is award chips), branch
locator, compliance/localisation proof, package comparison aimed at buyers, and
a case-study strip.

---

## 6. Plan — ranked section menu for Operit

Ranked by conversion value for POS/CRM, cheapest first inside each band.

| # | Section | Why it matters | Reuse / new | Where it can go today | Effort |
|---|---|---|---|---|---|
| S1 | **Package comparison** | The buyer question is “POS or CRM or both?”; a matrix answers it faster than three cards | **Reuse** `comparison` — generalise it from `ProductPage` to a section field | Pricing, Features, Home | S |
| S2 | **Onboarding / import steps** | “No migration project” is the core promise; a 5-step strip proves it | **Reuse** `process` on Pricing + Home | Pricing, Home | S |
| S3 | **Product screens walkthrough** | POS/CRM are visual; a screenshot strip carries more than copy | **Reuse** `gallery` as a section | Services, Features, Home | S |
| S4 | **Proof band (customer/branch logos or counts)** | Social proof is the missing rung between features and pricing | **New** `trust_band` (or `badges` rework) | Home, Pricing, Services | M |
| S5 | **Integrations grid** (payment terminals, printers, accounting, WhatsApp) | “Does it fit what I already run?” blocks deals | **New** `integrations` | Features, Pricing | M |
| S6 | **ROI / payback calculator as a section** | The home outcome framework already has the maths, locked inside one page | **Promote** the JS to a block | Pricing, Home | M |
| S7 | **Case study / branch story strip** | One named deployment beats three anonymous quotes | **New** `case_studies` (extends testimonial shape with a link + metric) | Home, Pricing, Features | M |
| S8 | **Migration/import explainer** | “We import your products and customers” is asserted but never shown | **New** `migration` (steps + supported sources) | Pricing, Services | M |
| S9 | **Branch locator / multi-branch map** | The multi-branch promise is abstract without a picture | **New** `branches` | Home, Services | L |
| S10 | **Bilingual proof section** | Arabic/English is claimed in every package; show the same screen in both directions | **New** `bilingual_proof` (two-up screenshot) | Features | L |

S1–S3 are the highest value per hour: they are content-shaped reuses, and both
roads already render them.

---

## 7. Guide — adding a section option end to end

### 7.1 Decide the shape first

1. Does an existing block say the same thing with different words? Reuse it
   (`comparison`, `process`, `gallery`). Reuse keeps `block_coverage` green and
   costs no template.
2. Is it a new **section** (heading + list) or an **item** block rendered inside
   another section? Sections get their own panel field and a slot in
   `page_content.html`; items do not.
3. Which page models may host it? Prefer adding to `SectionStackMixin` if three
   or more pages want it; add a single field if only one does.

### 7.2 Backend: block + template

```python
# apps/content/blocks.py
class IntegrationsSectionBlock(blocks.StructBlock):
    eyebrow = blocks.CharBlock(max_length=80, required=False)
    title = blocks.CharBlock(max_length=200)
    description = blocks.TextBlock(required=False)
    items = blocks.ListBlock(IntegrationBlock())   # icon/title/description/link

    class Meta:
        icon = "list-ul"
        label = _("Integrations section")
        template = "content/blocks/integrations.html"
```

Add the block type to the section registry near the top of the same file:

```python
SECTION_STACK_FIELDS = [ ..., "integrations" ]
```

Create `apps/content/templates/content/blocks/integrations.html`, using the
existing token classes (`.card`, `.tag-marker`, `container-fusion`,
`reveal`/`--reveal-i`) so it looks native on both roads. Mirror the markup of
`features.html` — it is the closest section.

### 7.3 Backend: page field + admin panel

```python
# apps/pages/models.py — inside the model (or SectionStackMixin)
integrations = StreamField(
    [("integrations", IntegrationsSectionBlock())],
    use_json_field=True, blank=True, verbose_name=_("Integrations"),
)
# panels
FieldPanel("integrations", classname=SECTION_PANEL_CLASS),
```

If the model only gained a field, also add it to the seed and (for the live
database) to `rebrand_operit` — seeding backfills **empty** fields only, so an
existing database will not pick up new defaults.

```bash
cd backend
DB_TYPE=sqlite PYTHONPATH="$PWD:$PWD/apps" ../../../.venv/bin/python manage.py makemigrations pages
```

### 7.4 Backend: render slot

`page_content.html` is a **fixed sequence**, not a loop over the registry. Add:

```django
{% with integration_blocks=localized_blocks.integrations %}
  {% if integration_blocks %}{% for block in integration_blocks %}{% include_block block %}{% endfor %}{% endif %}
{% endwith %}
```

Place it where the section belongs in the page story (after `features`, before
`pricing`), and extend the file's header comment so the documented sequence
matches the code. Use `localized_blocks.<name>` rather than `page.<name>` so the
language overlay keeps working.

### 7.5 API contract

Add the flattening rule if the block becomes a bare item list:

```python
# apps/pages/api.py
SECTION_ITEM_LIST_KEYS = { ..., "integrations": "items" }
```

If it stays block-level (like `pricing`), no entry is needed — but
`block_coverage` fails on a stale entry, so re-run it either way.

### 7.6 Astro side

- Backend-rendered page (`BackendPage`): nothing to do.
- Hand-composed page: either convert it to `<BackendPage slug="…" />` (preferred
  — it removes a whole class of drift) or add an explicit render from
  `pageData.integrations` plus a component in
  `frontend/src/components/blocks/`.
- Do **not** add a second Astro implementation for a page that is already
  backend-rendered; that is how the eight dead components in §4.3 happened.

### 7.7 Content

1. `seed_pages.py` — add the section to the page's seed dict (fresh databases).
2. `rebrand_operit` — add a `_update_page` call for existing databases
   (idempotent, publishes a revision).
3. Run `--dry-run` first, then apply.

### 7.8 Gates

```bash
cd backend
DB_TYPE=sqlite PYTHONPATH="$PWD:$PWD/apps" ../../../.venv/bin/python manage.py check
DB_TYPE=sqlite PYTHONPATH="$PWD:$PWD/apps" ../../../.venv/bin/python manage.py block_coverage
DB_TYPE=sqlite PYTHONPATH="$PWD:$PWD/apps" ../../../.venv/bin/python manage.py test apps.pages.tests
cd ../frontend && npm run check && npm run build
cd .. && make parity        # both servers up; add the path to KNOWN_DRIFT only if it is real debt
```

Then render the page on both roads and confirm the section appears once, with
the same text.

### 7.9 Checklist

- [ ] Block class + `Meta.template` + template file
- [ ] `SECTION_STACK_FIELDS` updated
- [ ] Page-model `StreamField` + panel (+ migration)
- [ ] Slot in `page_content.html` using `localized_blocks`
- [ ] `SECTION_ITEM_LIST_KEYS` updated (only if flattened)
- [ ] `seed_pages` dict + `rebrand_operit` step
- [ ] Astro: converted page or explicit render
- [ ] `block_coverage`, `check`, page tests, `astro check`, build, parity
- [ ] Plan/CHANGELOG entry with the evidence

---

## 8. Follow-up register — status after the rebrand

| ID | Register item | Status now | Note |
|---|---|---|---|
| C1 | Page-copy translations (0 rows) | **Open** | Unchanged; now more visible because the Operit copy is English-only |
| C2 | Roles enforcement | **Open** | Unchanged |
| C3 | Login completion (MFA, social onboarding) | **Open** | The two failing tests in the last run are the Google env vars, not the flow |
| C4 | Blog + webinar listing merge | **Open, lower value** | The catalogue is LMS-shaped behind an Operit-sessions page; decide whether the LMS surface survives before merging listings |
| C5 | Remaining `x-show` panels | **Open** | Mechanical, wide |
| C6 | Public profile card + private-tab cache contract | **Open** | Unchanged |
| C7 | Astro request-scoped language | **Open** | `output: 'static'` still |
| C8 | RTL audit for the Arabic catalogue | **Open** | Also applies to the new package/features copy |
| C9 | Webinar replay access not asserted | **Open** | Test gap |
| C10 | Parity debt (phases, products, shop) | **Partly obsolete** | Django now 301s `/services/phases/*` and `/products/*`; those five `KNOWN_DRIFT` entries describe a state that no longer exists and should be re-measured and pruned. `/shop/` remains a genuine hydration gap |

### 8.1 New items found in this audit

| # | Item | Why it matters | Size |
|---|---|---|---|
| N1 | Stale `KNOWN_DRIFT` entries (phases, four products) | The parity gate is measuring ghosts; `--strict` will not fail on them and the baseline rots | S |
| N2 | Eight dead Astro block components (§4.3) | Duplicate implementations invite edits that never render; `Testimonials.astro` still carries the fictional quotes | S |
| N3 | `/brand/` renders the section heading with an empty board grid | The page's only content is a hero + CTA today | M |
| N4 | `brand_spec.py` still holds award-era and `structa-*` stories | Dead data that would resurface if product pages return | S |
| N5 | Plan prose still describes events/awards (§3) | New contributors read the plan first | M |
| N6 | Seed still creates the awards catalogue then retires it | Every fresh seed runs a 22-change retirement pass; the catalogue content is still source | M |
| N7 | Hand-composed pages bypass backend sections (§4.4) | Any new section silently misses `/`, `/contact/`, `/brand/`, `/webinars/` | M |
| N8 | No `sections` stack on `HomePage`/`PricingPage`/`ServicesPage` | The pages that convert cannot host testimonials/proof without a migration | M |

### 8.2 Recommended order

1. **N1 + N2** (an afternoon, removes false signal and dead code).
2. **S1–S3** (reuse `comparison`, `process`, `gallery` as sections) — the
   fastest visible product gain.
3. **N8** — give Home and Pricing the section stack, then N7 (convert the two
   highest-traffic hand pages to `BackendPage`).
4. **S4–S6**, then **N3/N4**, then the rest of the section menu.
5. C-series items as their own workstreams; do not fold them into section work.

---

## 9. What this document did and did not do

Done: ran the three plan-level checks (Django, block coverage, Astro type
check + build), measured the page/field matrix and component usage, audited the
five plan files, reconciled the register, and wrote the add-a-section guide and
the ranked section menu.

Not done: no section was added, no page-model migration was created, no dead
component was deleted, and no C-series item was implemented. Those are the
steps in §8.2 — each one starts with a decision (which page, which section,
which product premise), and the guide in §7 is the recipe once that decision is
made.


## Rebrand sweep hand-off — 2026-11-23

**Completed via rebrand sweep (verified):**
- /brand/ grid populated with Operit POS+CRM boards (operit-pos + operit-crm ProductPages, live ProductPages under ProductsPage)
- `brand_spec.py` fixed: removed duplicate `operit-pos` key, corrected indentation, `get_brand_boards()` now returns 2 boards
- `get_product_cards()` returns 2 cards with correct href: `/products/operit-pos/` and `/products/operit-crm/`
- All 5 public defaults rewritten from Structa Cloud to Operit POS/CRM copy
- All build/checks pass: npm run build (37 pages, exit 0), npm run check (0 errors), manage.py block_coverage (84 declarations, 20 section types)

**Impact on sections inventory:**
- No new sections added; rebrand did not change section types or block declarations
- `block_coverage` remains at 84 declarations across 20 section types — all templates load
- `astro check` passes: 129 files, 0 errors, 17 hints (unchanged)
- `npm run build` produces 37 pages — no regressions

**No section deletions or additions were required** as part of the rebrand; the Operit POS/CRM boards replaced the old Structa Cloud branding only.

**Section types still available (registry, §4.1, unchanged):**
HomePage: hero, outcomes, blog, cta | AboutPage: hero, stats, features, testimonials, badges, pricing, faq, cta | PricingPage: hero, pricing, faq, cta | FeaturesPage: hero, stats, features, testimonials, badges, pricing, faq, cta | BrandPage: hero, palette_overrides, cta | etc.
