# Fragment contract — HTMX page fragments, options, args, context

> **Status:** Active
> **Product:** [`Clients/custom-platform/`](../../) (unified Custom Platforms)
> **Branch:** `generic`
> **Related:** [`render-flow.md`](../../../docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md), [`landing.md`](../../../docs/plans/custom-platforms/moustafa/documentation-custom-platforms-landing.md),
> `docs/fragments.md` (this file)

## What this page describes

A single declaration — `apps/handlers/fragments.py` —
that all three HTML-fragment surfaces read:

* the **PageHandler** views (`apps/handlers/views.py`) — full documents on the Django road
* the **fragment endpoint** (`/fragment/pages/<slug>/`) — the HTMX content region both roads swap
* the **frontend shell** (`Header.astro`, `Footer.astro`, `Layout.astro`) — HTMX navigation attributes

The point is that a page is now **one declaration**, not a scattered set of per-view helpers that
the fragment endpoint had to duplicate by hand.

## How a page is described

A page is a `FragmentSpec`:

```python
FragmentSpec(
    name="product",        # stable contract name (`?fragment=product`)
    model="ProductPage",   # Wagtail model class name the spec applies to
    slug="product",        # fallback slug for index/singleton pages
    args=("slug",),        # URL args the endpoint consumes (`<slug>` for detail pages)
    route="/products/{slug}/",          # public URL of the page
    template="pages/product.html",      # full-document template (non-HTMX road)
    fragment="pages.fragments.page",   # dotted fragment identifier (HTMX road)
    context_extra=("product_cards", "show_stack_strip"),
    context_overrides={"breadcrumbs": [...]},   # alternate views over the same page
    options={"scroll": "auto"},        # per-fragment swap option overrides
)
```

* `name` — the contract key surfaced by `?fragment=<name>` (the alternate-view argument) and
  reported as `X-Fusion-Fragment` on HTMX responses.
* `args` — what the endpoint needs to resolve a page. `("slug",)` marks detail pages whose URL
  takes the Wagtail slug; everything else is a singleton/index page pinned by its seeded slug.
* `route` — the public URL of the page, used by the frontend to map `/` → `/fragment/pages/home/`,
  `/about/` → `/fragment/pages/about/`, etc.
* `context_extra` / `context_overrides` — the per-page extras the shared builder contributes and the
  alternate views that keep `?fragment=about_services` rendering the consolidated About→Services document.
* `options` — per-fragment swap overrides merged over the global defaults.

A `FRAGMENTS` tuple holds every page fragment in menu order (20 entries): `home`, `about`,
`about_team`, `about_startup`, `about_founder`, `about_services`, `services`, `pricing`, `blog`,
`blog_post`, `products`, `product`, `brand`, `features`, `contact`, `faq`, `privacy`, `shop`,
`phase`, `prompt`.

## Fragment options — the swap contract

Options describe **how a fragment is swapped**, not what it contains. They are resolved once by
`fragment_options()` and published three places:

1. the `fusion_fragment` context key on every fragment/document,
2. the `X-Fusion-Fragment` / `HX-Retarget` / `HX-Reswap` / `HX-Push-Url` **response headers**
   the fragment endpoint echoes for HTMX requests,
3. the `GET /apis/fragments/` payload the Astro shell renders its HTMX navigation attributes from.

Default options live in `apps/handlers/fragments.py`
(`DEFAULT_FRAGMENT_OPTIONS`), overrideable per-fragment (`spec.options`) and globally through
`settings.FUSION_FRAGMENTS["options"]`:

```python
FUSION_FRAGMENTS = {
    "options": {
        "target": "#page-region",       # the stable swap target on both shells
        "swap": "innerHTML",           # the swap strategy
        "push_url": True,              # push the canonical page path into history
        "history": True,
        "scroll": "top",
        "sse": True,
        "timeout_ms": 15000,
    },
    "nav_link_attr": "data-fusion-nav",  # attribute marking navigation links
}
```

`target` is the stable swap target **both shells render** (`id="page-region"` on
`Layout.astro` and `pages/base.html`). The fragment response still wraps its content in
`id="page-content"` (asserted by the page tests); the two ids never collide.

`push_url` is why the address bar shows `/about/` after a header click even though the request went
to `/fragment/pages/about/` — the fragment endpoint reflects the page's canonical `url` in
`HX-Push-Url` so the fragment endpoint itself never appears in the address bar.

`transport` is computed from the request's `Accept` header (`text/event-stream` → SSE, otherwise
HTML). The SSE path is the same fragment, streamed as one `fragment` event by the django-fusion
streamer — no client fallback.

## Fragment args — how endpoints are resolved

Detail endpoints are resolved by `spec_for_slug(slug)` from the requested URL kwarg; the spec's
`endpoint_for(slug)` builds the fragment URL:

```python
endpoint_for_slug("operit-pos")   # -> "/fragment/pages/operit-pos/"
endpoint_for_slug("why-landing...")# -> "/fragment/pages/why-landing-pages-as-documents/"
```

Index/singleton endpoints are pinned by slug (`home`, `about`, `services`, …) — the spec
`endpoint_for(self.slug)` is the stable fragment URL for that page.

The Astro shell does **not** hardcode fragment URLs. `Header.astro` and `Footer.astro` render
HTMX attributes from the backend contract (`/apis/fragments/` → `routes`), with the shared
`htmxNavAttributes()` (the fusion-js `modules/nav` module plus the project `src/fusion/nav.ts`
binding) producing the attribute map:

```html
<a href="/about/"
   hx-get="/fragment/pages/about/"
   hx-target="#page-region"
   hx-swap="innerHTML"
   hx-push-url="/about/"
   data-fusion-nav>About</a>
```

External links (GitHub, LinkedIn) get an empty attribute map — the plain `href` keeps working.

## Fragment context — the shared builder

`build_page_context(request, page, spec=..., extra=...)` is **the one context builder** for both
roads. Previously the full-document road (`LandingPageView`) and the fragment endpoint each had their
own helpers for localized blocks, breadcrumbs, nav items and per-page extras — duplicated, easy to
drift. Now they share `build_page_context`, so a fragment can never render a different breadcrumb
trail, subnav state or localization than the full document it replaces.

Guaranteed context keys (`BASE_CONTEXT_KEYS`):

* `page`, `content`
* `localized_content`, `localized_blocks`, `localized_body`
* `content_language`, `breadcrumb_current`, `breadcrumbs`
* `about_subnav_current`, `show_stack_strip`
* `nav_items`, `site_name`
* `fusion_render_first`, `fusion_render_mode`
* `fusion_fragment` (the resolved options for this request)

Per-page extras are registered in `PAGE_EXTRAS` and applied by `apply_page_extras()`:

* `PhasePage` → `phase_outcomes`, `phase_prompts`
* `PromptPage` → `phase`, `localized_phase`
* `BrandPage` → `brand_boards`, `display_mode`
* `ShopPage` → `shop_items`

Alternate views over the same page live in `spec.context_overrides` and are selected by
`?fragment=<name>` (currently `about_services`, the consolidated /about/services/ document).

## The fragment API payload

`GET /apis/fragments/` (and `manage.py fragment_contract`, and `manage.py fragment_contract --check`)
all read the same `contract_payload()`:

```json
{
  "version": 1,
  "source": "django-fusion",
  "target": "page-region",
  "endpoint": "/fragment/pages/{slug}/",
  "options": {
    "target": "#page-region",
    "swap": "innerHTML",
    "push_url": true,
    "history": true,
    "scroll": "top",
    "sse": true,
    "timeout_ms": 15000
  },
  "base_context": ["page", "content", "localized_content", "..."],
  "routes": {
    "/":        {"name": "home",     "endpoint": "/fragment/pages/home/",        "push_url": "/",        "args": []},
    "/about/":  {"name": "about",    "endpoint": "/fragment/pages/about/",       "push_url": "/about/",  "args": []},
    "/about/services/": {"name": "about_services", "endpoint": "/fragment/pages/services/?fragment=about_services", ...}
  },
  "fragments": [
    {"name": "home",     "model": "HomePage",      "args": [],        "context": ["page", "...", "about_subnav_current"]},
    {"name": "product",  "model": "ProductPage",    "args": ["slug"],  "context": ["page", "...", "product_cards", "show_stack_strip"]},
    ...
  ]
}
```

`routes` is what the frontend renders the Header/Footer HTMX attributes from; `fragments` is the
authoritative reference of every fragment, its args, its template and the context keys it guarantees.

## What the commands are

* `make contract` / `make contract-check` — print the contract / fail on drift.
* `manage.py fragment_contract` — readable summary of every fragment (name, model, endpoint, args)
  plus `base_context` and per-fragment extras.
* `manage.py fragment_contract --json` — same payload as `GET /apis/fragments/`.
* `manage.py fragment_contract --check` — exit 1 on drift: missing templates, duplicate contract
  names, detail fragments without `args`, pages without a public route. Wired into the backend
  `check` target so CI fails before a broken swap reaches a deployed stack.

## Astro land

The frontend binding is `src/fusion/nav.ts` — a thin project wrapper
over `fusion-js/modules/nav`. It exports `htmxNavAttributes`, `isFragmentNavigable`, the nav
runtime `installHtmxNavigation`, and the ship constants. The shared runtime stays in the framework-
agnostic `fusion-js/plugins/nav.ts` module so other products (and the Django road) can reuse the same
detection / attribute logic without copying it.

`Layout.astro` renders `<main id="page-region" data-fusion-target="page-region">` — the stable swap
target shared with the Django road (`pages/base.html`). The HTMX bootstrap is now loaded on every
page (`<script>import '../lib/htmx-bootstrap'</script>` in Layout) because navigation swaps on every
page; `HtmxBootstrap.astro` stays for pages that mount fragments directly and is idempotent.

The inline runtime in `pages/base.html` is the Django-road mirror of `fusion-js/modules/nav.ts` — it
keeps the title, active nav state, canonical URL, scroll and `fusion:navigated` in sync after a
content-region swap, exactly like the Astro-side runtime.

## Django template tag

`{% hx_nav href %}` (`apps/pages/templatetags/fusion_extras.py`) renders the HTMX attributes for an
internal page link from the same contract the frontend uses; external links get nothing. Used in
`header.html` (nav links + dropdowns), `footer.html` (link columns), and the fallback link list for
pages rendered outside the handler pipeline (e.g. the 404 page).

## Related

* [`render-flow.md`](../../../docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md) — the accepted render road contract this extends.
* [`landing.md`](../../../docs/plans/custom-platforms/moustafa/documentation-custom-platforms-landing.md) — landing frontend + content contract.
* `apps/handlers/fragments.py` — the single source of truth.
* `fusion-js/modules/nav.ts` — the shared,
  framework-agnostic nav runtime.
* `src/fusion/nav.ts` — this project's binding.

## One attribute, two conventions

`data-fusion-fragment` is written by the **Django** side and read by the **frontend**
runtime, and the two sides mean different things by it:

* **Marker (Django convention).** `pages/fragments/page.html`,
  `pages/fragments/brand.html` and the framework's `{% fusion_body_data %}` /
  `fusion/components/table.html` stamp the fragment **name** — `home`, `brand`,
  `pages.fragments.page`. It is an identity marker: no request consumes it.
* **Endpoint (frontend convention).** `fusion-js/modules/fragments.ts`
  (`loadFragment` / `refreshFragments`) documents the same attribute as the
  **URL** to fetch and swap into the node.

Those two meanings collide. A name is not a URL, so `fetch("shop")` on `/shop/`
resolves to `/shop/shop` and 404s — the Astro road hit this on *every*
`BackendPage` (verified 2026-12-05: 12 stray 404s across `/about/`, `/shop/`,
`/brand/`, `/award-nights/`, `/conferences/`). The Django road never did, because
it does not run the frontend fragment loader.

`src/fusion/fragments.ts` resolves the ambiguity by **shape**: a root-relative
path (`/fragment/…`) or an absolute URL is an endpoint and is hydrated; anything
else is a marker and is skipped (`isFragmentEndpoint`). Nothing in this project
ships a marker that expects a fetch, so the rule costs nothing today and keeps a
future marker author from minting a 404.

Consequences to preserve:

* Adding a fragment is still one backend declaration in
  `apps/handlers/fragments.py`; the frontend attributes follow from
  `GET /apis/fragments/`.
* A runtime-fetched fragment (`data-fusion-fragment="/fragment/pages/<slug>/"`)
  is the only case that triggers a request on load.
* If `django-fusion` ever standardises one meaning for the attribute, drop
  `isFragmentEndpoint` and this section together.
