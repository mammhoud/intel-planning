# Custom Platforms (structa-main) — Documentation Index

> **Canonical product path:** `Clients/custom-platform/`
> **Runtime identity:** `structa-main` · **Dispatcher aliases:** `WEBSITE=structa-main`, `WEBSITE=structa-lms`, `WEBSITE=structa-landing`, `WEBSITE=structa`, `WEBSITE=lms`, `WEBSITE=core`
> **Main docs:** [`Clients/custom-platform/docs/`](../../custom-platform/docs/documentation/README.md)

<!-- AI-generated: review needed -->

This directory is the **project docs project** for the unified Custom Platforms product
(LMS courses/enrollment/progress/profile merged with the landing marketing/catalog
shell). It is the single source for product-level documentation; the reader-facing
site lives in the main docs tree.

## 📚 Project Docs

| Doc | Covers |
|-----|--------|
| [Setup & Build](SETUP_AND_BUILD.md) | Unified product setup, backend + frontend build/run |
| [Catalog & Fusion](CATALOG_AND_FUSION.md) | Catalog shell + fusion rendering model |
| [Project Design](PROJECT_DESIGN.md) | Product design decisions |
| [Templates](TEMPLATES.md) | Template architecture and conventions |
| [Wagtail Render Model](WAGTAIL_RENDER_MODEL.md) | Page/StreamField render pipeline |
| [Recommendations](RECOMMENDATIONS.md) | Recommended priorities |
| [Use Cases](USECASE.md) | Product use cases |
| [ADR — Merge projects into products](adr/0001-merge-projects-into-products.md) | Architecture decision record |

## 🔒 Startup Strategy

- [Custom Platforms market strategy](../../../docs/planning/startup/custom-platform.md) — MVP canvas, TAM/SAM/SOM, SaaS services, ideal clients, research backlog
- [Full portfolio strategy](../../../docs/planning/startup/STRATEGY.md) — consolidated master

## 🔗 Related

- [Main docs — Custom Platforms](../../custom-platform/docs/documentation/README.md) — reader-facing product docs
- [Legacy Custom Platforms Landing docs] — retired (merged into unified product)
- [django-fusion](../../../libs/django-fusion/README.md) — shared framework used by this product

## Remarks & Notes

- This directory is the canonical home for the shared Custom Platforms docs; the legacy
  `structa-landing/` copy keeps only landing-specific files and links here.
- Keep paths synchronized with the dispatcher aliases in `Makefile`.
