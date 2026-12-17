# operit-custom-platform project

This directory is the standalone Operit Custom Platform Research medical research center — the public
`custom-platform-research.com` runtime. It owns its backend, Astro frontend, Compose stack, and
`db_ctc` database; it does not share runtime state with `Clients/structa-lms/`
(Structa/LMS) or `Clients/structa.cloud/`.

The medical research catalog and Wagtail page tree are seeded from
`backend/assets/fixtures/dump-data.json` (the archived Operit Custom Platform Research website dump) and
`backend/apps/learning/fixtures/medical_research_catalog.json`.
