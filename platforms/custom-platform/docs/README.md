# Custom Platforms Main project documentation

This directory contains documentation owned by the unified Custom Platforms Main project.
The repository-facing product docs live in the central registry at [`docs/plans/custom-platforms/`](../../../docs/plans/custom-platforms/README.md);
project-local documents describe implementation details that belong beside the
source tree.

## Documents

| Document | Purpose |
|---|---|
| [`landing-fusion-render-flow.html`](landing-fusion-render-flow.html) | Standalone visual reference for the full HTML, HTMX fragment, Astro data API, local Compose, and production Compose paths |
| [`erd/`](erd/) | Generated data-model diagrams |
| [`fragments.md`](fragments.md) | The fragment contract — one declaration in `apps/handlers/fragments.py`, options / args / context |
| [`islands.md`](islands.md) | Island architecture — the five islands and the Alpine magic rule per context |

Product **plans** (master plan, design pass, open-item register, flow diagrams)
live in the central registry at [`docs/plans/custom-platforms/`](../../../docs/plans/custom-platforms/README.md)
— folded there on 2026-12-11 (see `docs/plans/deletion-manifest.md` DOC-0095).

## Use cases covered

- Public catalog, blog, and SEO pages use the Django/Wagtail Fusion road.
- Small mutations and partial updates use HTMX fragments.
- Learner dashboards and course-player islands use Astro with JSON data APIs.
- Local development uses the Compose override and published localhost ports.
- Production rollout uses the base Compose file and the root deployment environment.
- Make targets are the single command surface for local work, checks, tests, and deployments.

## Source-of-truth files

- [`../Makefile`](../Makefile)
- `../docker-compose.yml`
- `../docker-compose.override.yml`

## Remarks & Notes

- The project directory is `Clients/custom-platform/`; `structa-lms` and
  `structa-landing` are compatibility aliases, not separate current runtimes.
- Do not put credentials or a production `.env` in this documentation tree.
- Generated ERD output is not a replacement for the Django model source.

## Operator Guides

- [Controls & Messaging](plans/controls-and-messaging.md) — Admin controls, chat, video-moment quizzes, teacher editing, shared Operit tokens (PL-121–PL-134)

<!-- AI-generated: review needed -->
