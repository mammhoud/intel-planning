---
name: operit-doc-authoring
description: "Operit documentation authoring — the repo-tuned writing skill for the docs/ site (Docus/Nuxt pipeline). Enforces emoji headers, ## Remarks & Notes, AI-generated review markers, language-hinted code guides, mermaid architecture diagrams, mermaid ERDs, real preview-image pointers (resolved, not invented), frontmatter with object/attributes/tags/links, canonical paths + aliases, and EN/AR parity via the docs Arabic mirror. Use for any documentation work in this repo: new pages, rewrites, package guides, startup/strategy docs, product docs, and bilingual translations. Companion to the operit-docs conventions skill; resolve every path through operit-workspace."
tags: [documentation, docs, docus, mermaid, bilingual, arabic, operit]
argument-hint: "<what to document and which product>"
---

# Operit Doc Authoring — Powerful Documentation Skill

## 1. Skill Meta

**Name:** operit-doc-authoring
**Triggers:** "write docs for", "document X", "rewrite this doc", "add diagrams", "translate to Arabic", "enhance the documentation", "create a package guide".
**Companion skills:** `operit-docs` (conventions + doc types) · `operit-workspace` (resolve every path) · `content-production` (marketing/SEO content) · `documentation-writer` (Diátaxis structure).

## 2. The Non-Negotiables

Every generated document **must** include:

1. **Emoji headers** — H1 + H2 with an emoji (🎓 🏥 🤝 🤖 💳 🧩 🚀 📚 ⚙️ 🔒 …). One per major section; never decorative spam.
2. **`## Remarks & Notes`** — mandatory closing section with operational caveats ("watch out for X", "tested with Y", "middleware order matters").
3. **`<!-- AI-generated: review needed -->`** — marker on AI-written content.
4. **Language-hinted code blocks** — `bash`, `python`, `django`, `yaml`, `nginx`, `astro`, `typescript`. Use **real resolved paths and real commands** — resolve them with `operit-workspace`, never invented ones.
5. **Diagrams** — one mermaid diagram per architecture-heavy page:
   - `graph LR` / `graph TB` for architecture and "where used" maps.
   - `erDiagram` for models/schema pages.
6. **Preview pointers** — reference real images under the `docs-assets` entity
   (`docs/assets/previews/` or `docs/assets/screenshots/`) **after resolving them**;
   never invent a path. If the image does not exist, omit the pointer rather than
   shipping a broken link.
7. **Frontmatter** — every page, following the current docs app convention
   (Affine-style graph block with `object/attributes/tags/links`; check an
   existing page in the same section and copy its exact shape):
   ```yaml
   ---
   title: ...
   description: ...
   object:
     type: "guide" | "reference" | "product" | "private-strategy" | "package-guide"
     id: "docs.<route>"
   attributes:
     source_path: "<path>"
     canonical_route: "/docs/en/<route>"
     source_of_truth: "repository-markdown"
     owner: "<product>"
     status: "maintained"
   tags:
     - operit
     - <section>
   links:
     - label: "Documentation home"
       to: "/docs/en/"
   ---
   ```
   Use the docs app's link directive for links — never a raw `href`.

## 3. Canonical Paths & Aliases

Resolve all of these through `operit-workspace`; the table shows **which entity
to ask for**, because the directory names are the part that keeps changing:

| Entity | What it is | Known aliases (internal only) |
|--------|-----------|-------------------------------|
| `product-structa` | Structa unified | `structa-lms`, `structa-landing`, Structa Landing |
| `product-ctc` | CTC Research | `ctc`, `ctc-research.com` |
| `product-operit-crm` | Operit CRM | `crm`, `inventory` (dispatcher aliases) |
| `product-operit-pos` | Operit POS | `pos`, edition names |
| `product-platform` | Structa Dev platform | — |
| `django-fusion` | Shared framework library | — |
| `docs-root` | The docs site | `docs/docus` (legacy, no longer present) |
| `docs-arabic` | Arabic content mirror | `docs/docus/ar-content` (legacy) |

Rule: **resolve, then write.** If a resolved path disagrees with something
already committed, that is a documentation bug worth fixing in the same change.

## 4. Where Things Live

- **How-to guides** → the guides section of the docs tree.
- **Product docs** → `docs/products/<product>/` (structa, operit, pos, cms, crm, planinc) — resolve, since older trees used `docs/<product>/`.
- **Library docs** → the `django-fusion-docs` entity (`DF-0NN` numbering).
- **Strategy (private)** → the startup section 🔒 (MVP canvas, TAM/SAM/SOM, ideal clients). Keep it frontmatter-tagged so it never leaks into public output.
- **Plans & ADRs** → `docs/plans/` or `docs/decisions/`.
- **AI/agents** → `docs/ai/`.
- **Arabic** → the `docs-arabic` entity at the *same route*, not a subfolder of the docs app.

## 5. Bilingual Rule (EN/AR)

For user-facing pages, also write the Arabic mirror at
`<docs-arabic>/<same-route>.md`: natural RTL Arabic, same H2 structure,
`## Remarks & Notes` → `## ملاحظات وإرشادات`, same frontmatter minus the
generated graph block. Link to `/docs/en/<route>` for the full English source.

## 6. Workflow

1. **Search first** — `grep -r` the docs tree for existing coverage; link, don't duplicate. (`rg` is not installed here.)
2. **Resolve the target section** via `operit-workspace` — don't infer it from a previously-seen path.
3. **Plan the structure** — outline H2s before writing prose.
4. **Write** with the non-negotiables above.
5. **Consolidate** — if the page duplicates another, merge and delete the loser.
6. **Validate** from the resolved docs root:
   ```bash
   cd <docs-root> && npm run prepare-content && npm run validate-content
   ```
   Fix any frontmatter failures.
7. **Review the diff** for stale paths, secrets, and scope leakage.

## 7. Quality Gates

- [ ] Frontmatter present (follow the exact shape of a sibling page in that section; no raw `href`).
- [ ] `## Remarks & Notes` at the end.
- [ ] `<!-- AI-generated: review needed -->` on AI sections.
- [ ] Mermaid diagram(s) for architecture/data pages.
- [ ] Real resolved paths + real commands (no invented paths).
- [ ] Preview image links exist under the `docs-assets` entity.
- [ ] Arabic mirror added for user-facing pages.
- [ ] `npm run validate-content` passes.
- [ ] No secrets, no duplicated content, canonical paths and aliases both stated.

## 8. Remarks & Notes

- The Arabic mirror path recorded here historically (`docs/docus/ar-content`) is
  stale. Resolve `docs-arabic` — it currently lands at `docs/ar-content/`.
- Frontmatter is versioned by the docs app, not by this skill. When in doubt,
  copy the frontmatter of the nearest existing page and change the identity
  fields. That is self-correcting where a hardcoded template is not.
- Preview/screenshot directories move with asset reorganisations. Resolve
  `docs-assets` rather than trusting a remembered directory.
