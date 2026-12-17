# Custom Platforms Custom Platforms Landing — Documentation

> **Legacy copy of the Custom Platforms Landing marketing site.**
> **Runtime identity:** `structa-landing` · **Canonical product:** `Clients/custom-platform/`
> **Dispatcher aliases:** `WEBSITE=structa-landing` and `WEBSITE=structa-lms` both map to `structa-main`.

<!-- AI-generated: review needed -->

## One docs project per product

The unified Custom Platforms product (LMS + landing/marketing shell) merged the Custom Platforms Landing
content, so its documentation is **one shared docs project** living in
[`Clients/docs/structa-main/`](../operit-custom-platform-main/README.md). This legacy copy keeps
only the files that are genuinely landing-specific and points at the canonical docs.

## Landing-specific files (kept here)

| Document | Description |
|----------|-------------|
| **[Setup & Build](SETUP_AND_BUILD.md)** | Custom Platforms Landing runtime: Astro + HTMX + Alpine frontend, Django + Wagtail backend, build/run commands |

## Canonical product docs (in structa-main/)

| Document | Description |
|----------|-------------|
| [Catalog & Fusion](../operit-custom-platform-main/CATALOG_AND_FUSION.md) | Catalog shell + fusion rendering model |
| [Project Design](../operit-custom-platform-main/PROJECT_DESIGN.md) | Unified product design decisions |
| [Templates](../operit-custom-platform-main/TEMPLATES.md) | Template architecture and conventions |
| [Wagtail Render Model](../operit-custom-platform-main/WAGTAIL_RENDER_MODEL.md) | Page/StreamField render pipeline |
| [Recommendations](../operit-custom-platform-main/RECOMMENDATIONS.md) | Recommended priorities |
| [Use Cases](../operit-custom-platform-main/USECASE.md) | Product use cases |
| [ADR](../operit-custom-platform-main/adr/) | Architecture decision records |
| [Setup & Build](../operit-custom-platform-main/SETUP_AND_BUILD.md) | Unified product setup/build |

## Remarks & Notes

- The six shared docs (CATALOG_AND_FUSION, PROJECT_DESIGN, TEMPLATES,
  WAGTAIL_RENDER_MODEL, RECOMMENDATIONS, USECASE) were byte-identical copies of
  the structa-main docs and were deleted here; `structa-main/` is the single
  source. Edit them there.
- Do not re-copy shared docs into this directory — link to
  `../operit-custom-platform-main/` instead.
- Per the repository map, `custom-platform` is the current filesystem
  location for the unified product; this directory is a kept legacy copy.
