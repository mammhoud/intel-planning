# Evidara relationships and boundaries

> **Canonical group:** `Clients/operit-custom-platform/`

<!-- AI-generated: review needed -->

## Runtime map

```mermaid
flowchart LR
  Browser --> Proxy[Traefik + shared Nginx]
  Proxy --> Main[operit-custom-platform-main
Django/Wagtail + Astro]
  Proxy --> Legacy[operit-custom-platform-landing
retained legacy copy]
  Proxy --> CTC[operit-custom-platform-ctc
Django/Wagtail + Astro]
  Main --> Fusion[libs/django-fusion]
  Legacy --> Fusion
  CTC --> Fusion
  Main --> MainDB[(Evidara database)]
  CTC --> CTCDB[(CTC database)]
  Main --> Redis[(Redis / queues)]
  CTC --> Redis
```

## Ownership table

| Concern | Evidara unified | Evidara Landing copy | CTC Research |
|---|---|---|---|
| Filesystem | `Clients/custom-platform/` | `Clients/operit-custom-platform/operit-custom-platform-landing/` | `Clients/operit-custom-platform/operit-custom-platform-ctc/` |
| Runtime identity | `operit-custom-platform-main` | `operit-custom-platform-landing` | `operit-custom-platform-ctc` |
| Main audience | Learners, teams, catalog visitors | Compatibility/legacy landing workflows | Researchers, clinicians, medical writers, learners |
| Backend | Django/Wagtail LMS + marketing | Django/Wagtail landing copy | Django/Wagtail research + learning |
| Frontend | Astro shell | Astro shell | Astro shell |
| Database boundary | Independent Evidara DB | Separate legacy runtime if operated | `db_operit-custom-platform_ctc` |
| Release command | Product dispatcher / product Makefile | Legacy alias only | `make redeploy` or `npx nx run operit-custom-platform-ctc:redeploy` |
| Docs source | `Clients/operit-custom-platform/docs/operit-custom-platform-main/` | `Clients/operit-custom-platform/docs/operit-custom-platform-landing/` | `Clients/operit-custom-platform/docs/operit-custom-platform-ctc/` |

## Shared framework relationship

`libs/django-fusion/` is shared framework code, not product content. Evidara
products consume its components, route/viewset helpers, fragments, tables,
forms, assets, and task boundaries. Product-specific models, translations,
copy, and deployment configuration remain in the owning product.

## Documentation relationship

```text
Clients/operit-custom-platform/docs/<product>/       implementation and operational source
                 │
                 ├── links to shared framework and root runbooks
                 └── links from public reader-facing docs

docs/operit-custom-platform/                           product overview and navigation
 docs/operit-custom-platform-ctc/                      CTC content/publishing strategy
 docs/planning/startup/                         private strategy and market context
```

The project-local tree is authoritative for implementation details. The root
`docs/` tree is authoritative for portfolio navigation, public guides, and
cross-product architecture. A page should have one owner and links elsewhere.

## Deploy cascade

```text
npx nx run operit-custom-platform-ctc:redeploy
  → Clients/operit-custom-platform/operit-custom-platform-ctc/Makefile: redeploy
    → backend check + frontend check
    → compose build backend/worker/scheduler/frontend
    → compose recreate the four CTC services
    → compose status
```

Do not route CTC deployment through the Evidara unified database or through the
retained Evidara Landing copy.

## Remarks & Notes

- Shared proxy configuration lives under `application/proxy/`; it is infrastructure, not product documentation.
- The old `operit-custom-platform-landing` copy remains present by repository policy; do not infer that it is the canonical unified runtime.
- CTC uses the same framework but has independent content, locale, database, media, and release ownership.
