# Feature documentation template

Use this to enhance files under the docs root (default `docs/plans/`). **Merge into an existing doc
when one exists; never duplicate.** Do not copy `plan.md` verbatim: the doc explains how to use and
maintain the feature, the plan records how it was built.

Contents: 1 Placement · 2 Template · 3 Enhancing an old doc · 4 Index, AGENTS.md and changelog · 5 Trace table

## 1. Placement (dynamic)

1. `python3 scripts/discover.py --area <area> --tags <PL-a,PL-b> [--edition <e>]` and take the top-scoring directory (algorithm: `references/discovery.md` section 4).
2. If a doc on the topic exists there, merge into it. Otherwise create `<feature-slug>.md` beside the related plans.
3. Reuse the structure of the neighbouring docs (same phases, same task granularity); change only what is feature-specific.
4. Cross-link related plans by `PL-###` tag, not by path.

## 2. Template

`````markdown
---
category: <backend | frontend | design | testing | data | release | planning | architecture>
status: active
---

# <Name>

## Overview

<What the feature does and why it exists. Two or three sentences.>

## When to use it

- <situation>
- <situation>

## Usage guide

### Install or import

```ts
import { InviteDialog } from "@/features/team/InviteDialog";
```

### Basic example

```tsx
<InviteDialog open={open} onOpenChange={setOpen} onInvite={(email, role) => invite(email, role)} />
```

### Configuration

| Option | Type | Default | Description |
|---|---|---|---|
| `open` | boolean | required | Controls visibility |
| `onInvite` | function | required | Called with email and role |

## States (for UI or stateful flows)

<Copy the interaction state matrix from usecase.md.>

## API or interface

<Props, endpoints, events, return values and errors.>

## Reusable prompts

### Extend this feature

```text
Read docs/plans/<dir>/<slug>.md and tags PL-###..PL-###.
Add <capability> without changing the public API.
Verify with <command>. Report files, tests and deviations.
```

### Add a related component

```text
Use spec-plan-docs COMPONENT with feature=<slug>, add=<ComponentName>,
path=<path>, sample="<usage sample>".
```

### Review this feature

```text
Review the implementation against PL-###..PL-### and docs/plans/<dir>/<slug>.md.
Find missing tests, stale docs and agent path impacts. Return findings in severity order.
```

## Related tasks and code

| Tag | Code path | Doc section | Status |
|---|---|---|---|
| PL-### | `<code-path>` | Usage guide | documented |

## Remarks

- PL-000: <plan-level decision, with the reason>
- <Known limitation or operational note>

## Follow-ups and suggestions

| Follow-up | Source | Suggestion | Priority |
|---|---|---|---|
| PL-### | PL-### | <suggestion> | P2 |

## Tags and traceability

- Plan: `docs/plans/specs/<slug>/plan.md`
- Use case: `docs/plans/specs/<slug>/usecase.md`
- Analysis: `docs/plans/specs/<slug>/analysis.md`
- Follow-ups: `docs/plans/specs/<slug>/followups.md`
- Agent impact: `docs/plans/specs/<slug>/agent-impact.md`
- Related decisions: <reserved tags from config, e.g. PL-019, PL-020>
`````

## 3. Enhancing an old doc

- Keep its existing headings and content; add missing sections from the template under them.
- Add `Remarks` and `Tags` sections when absent.
- Add `category:` frontmatter if missing (this makes later discovery exact).
- Add trace rows for every tag you touched; leave rows of other features alone.
- Never delete an old doc without approval; mark it `status: archived` instead and say why in `docs-impact.md`.

## 4. Index, AGENTS.md and changelog

- Update the docs index (`<docs_root>/README.md`) when it lists docs.
- Update `AGENTS.md` only if commands, paths, conventions or structure changed; say what in `agent-impact.md` "After".
- Update `CHANGELOG.md` or `PROGRESS.md` if the project keeps one: `find <docs_root> -name CHANGELOG.md -o -name PROGRESS.md`.

## 5. Trace table

| Tag | Code path | Doc section | Status |
|---|---|---|---|
| PL-### | `<code-path>` | `<section>` | documented |

Every task that changed code appears once. A tag with no doc section is either documented in the
doc's `Remarks` or a candidate follow-up.
