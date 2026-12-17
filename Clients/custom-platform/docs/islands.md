# Island architecture

> **Status:** Active
> **Product:** [`Clients/custom-platform/`](../../) (unified Custom Platforms)
> **Branch:** `generic`
> **Related:** [`fragments.md`](fragments.md) (the fragment contract both roads read),
> [`render-flow.md`](../../../docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md), [`landing.md`](../../../docs/plans/custom-platforms/moustafa/documentation-custom-platforms-landing.md)

## What an island is here

An island is one Alpine component with a **declared identity** — name, Alpine `data` key,
event contract, and a registration function. The registry is the single place every page-level
interactive component is listed: `src/islands/index.ts` (`ISLANDS` constant) plus the runtime
`src/islands/registry.ts`.

The invariant: the **Django road and the Astro road mount the same five islands** — the same
component names, the same `x-data` bind keys, the same document events. Each island has a small
`*.js` module that exports its `IslandDefinition`; the Astro entrypoint registers it, and the Django
road mirrors the same component inline in `pages/base.html`.

## The five islands

| Island | `data` key | Where used | Role |
|---|---|---|---|
| `render-mode` | `renderModeSwitch` | `<RenderModeSwitch />` | switches the content region between the HTML fragment road and the JSON data road |
| `product-grid` | `productGrid` | `<ProductGrid />` | re-renders the catalog from the Redux products slice |
| `product-language-filter` | `productLanguageFilter` | language filter bar | filter chips that dispatch `setLanguageFilter` |
| `shop` | `shopIsland` | `shop.astro` | storefront grid + cart, hydrated from `/apis/shop/` |
| `magnetic` | `magnetic` | `Hero.astro` | cursor-following CTA spring (progressively enhanced, reduced-motion aware) |

`render-mode`, `product-grid`, `product-language-filter` and `shop` are real interactive islands —
registered before `Alpine.start()`, the Django road has an equivalent inline registration,
and the runtime can observe them via `data-island="<name>"`.

`magnetic` is registered by Alpine.data but does not receive a `data-island` marker in the current
markup — it is documented as a component here but not fully treated as an observable island yet.

## How the registry works

`src/islands/registry.ts` defines the contract:

* `IslandDefinition` — `{ name, data, description?, emits?, listens?, register }`
* `ISLANDS` — the canonical list of every island on this site, in mount order
* `registerAll(alpine)` — registers every island's `Alpine.data()` factory
* `initIslandRuntime(islands)` — marks each `data-island="<name>"` root with
  `data-island-ready="true"` and dispatches `fusion:island:ready`; re-scans after HTMX swaps and
  fragment navigations so an island delivered by a fragment is observable exactly like a
  server-rendered one

The manifest (`window.__fusionIslands`) lists names, bind keys and the event contract. The startup
flow in `src/alpine.js` is now thin: install plugins, then `registerAll(Alpine)`.

## The event contract

Document-level events are the connection layer between islands and between islands and the server
road. Each island declares what it emits and listens to in its `IslandDefinition`; the registry
collects that into `window.__fusionIslands.manifest`.

Existing events:

* `fusion:navigated` — after a content-region swap, the nav runtime dispatches this. The `shop`
  island listens so it reloads from `/apis/shop/` when the cart may have changed server-side
  (footer badge, other road). `product-grid` and `product-language-filter` do not currently listen
  to it.
* `fusion:cart-changed` — emitted by `shop` after a JSON cart mutation (add/set/remove/checkout)
  with `{ count }` so the cart badge and the other road re-sync. The `shop` island also listens to
  it — another road moved the cart, reload the island state.

The Django road posts the same events from the same places: `pages/base.html` fires
`fusion:navigated` from the inline nav runtime, and the cart badge emits `fusion:cart-changed`
the same way the Astro shop island does.

## How an island is delivered

* **Astro / data API road**: Astro renders the shell + the island markup with `x-data`; the Alpine
  entrypoint mounts it on load. If the backend is down, the shell still renders; islands that
  depend on `/apis/` show their own fallback (the shop island falls back to a quiet note; the
  render-mode island shows a fallback template).
* **Django / Fusion road**: `pages/base.html` renders the same islands inline with the same
  `x-data` bind key, and the same Alpine plugins (`intersect`, `collapse`) load before Alpine. The
  difference is the initial data comes server-side through the fragment/endpoint context instead of
  a client fetch — the island is already seeded when Alpine walks the DOM.

The point of the registry is that a new page-level interactive feature is one `IslandDefinition`
added to `ISLANDS`, documented in this file, and mirrored inline on the Django road. It is not
buried in `alpine.js` or duplicated between the two roads.

## Writing a new island

1. Add the `IslandDefinition` to a `src/islands/<name>.js` module — `name`, `data`, `emits`,
   `listens`, `register(Alpine)`.
2. Register it in `src/islands/index.ts` → `ISLANDS`.
3. Mark its root in Astro markup with `data-island="<name>"` alongside the `x-data`.
4. Mirror the same `Alpine.data(<data>, …)` registration inline in `pages/base.html` for the
   Django road, with the same event handling.
5. Update this doc's table.
6. Add a focused test (see the test section below).

## Template help

* **Fragments**: `docs/fragments.md` — the fragment contract both roads read, plus the HTMX
  navigation attributes rendered from `GET /apis/fragments/`.
* **Plugins**: the `django-fusion` plugin layer (`libs/django-fusion/src/django_fusion/plugins/`)
  — HTMX detection, SSE, fragment streaming, the developer registry the product plugins publish into
  (`core/registry.py`).
* **Render roads**: `../../../docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md` — the accepted full-HTML / HTMX / Astro-JSON
  contract.

## Testing

* **Infrastructure test**: `frontend/tests/islands.test.mjs` asserts `ISLANDS` and the manifest
  shape — names, bind keys, and non-empty `emits`/`listens` lists.
* **Behavior tests** for an island's runtime behavior live next to the island module (e.g.
  `src/islands/shop.test.mjs` for the cart event contract). Keep the infrastructure test untouched
  so the manifest and mount order stay documented by it.
* **E2E**: the Playwright suite eventually covers header/footer nav swaps and the cart roundtrip on
  the live stack.
