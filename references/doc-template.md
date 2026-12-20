# Doc Template

Use this reference for Step 8 (refactor plan into project documentation).

## Guidelines

- Do **not** copy the plan verbatim.
- Enhance the existing doc **in place** (overview, usage guide, state matrix, API, examples, reusable prompts, related tasks and code, remarks, follow-ups, tags).
- Add `Remarks`, `Tags`, and `category:` frontmatter to old docs when missing.
- Update the docs index, `AGENTS.md` (only if commands, paths or conventions changed), and any changelog.
- **Never delete an old doc without approval.**

## Target Doc Structure (per doc)

```markdown
---
title: <Doc Title>
description: <One-line summary>
navigation:
  title: <Nav label>
  icon: i-lucide-<icon>
object:
  type: "<doc-type>"
  id: "docs.<section>.<slug>"
attributes:
  source_path: "<path>"
  canonical_route: "/docs/en/<route>"
  source_of_truth: "repository-markdown"
  owner: "<team-or-workspace>"
  status: "maintained"
  audience: "<audience>"
tags:
  - custom-platform
  - <category>
  - PL-<tag>
links:
  - label: "Related"
    to: "/docs/en/related"
    icon: "i-lucide-link"
ar_title: "<Arabic title>"
ar_description: "<Arabic description>"
---

# <Title>

> <One-sentence summary>

<!-- AI-generated: review needed -->

<!-- ar -->

# <Arabic Title>

> <Arabic summary>

<!-- AI-generated: review needed -->

<!-- /ar -->

## Overview

<What this doc covers, why it exists, who it's for>

## Planned vs Implemented (from project-design.md)

| Area | Planned | Implemented | Status |
|------|---------|-------------|--------|
| <area> | <n> | <n> | <planned|implemented|gap> |

## Usage Guide

<Steps to use the feature or follow the process>

## State Matrix

| State | Trigger | Next State |
|-------|---------|------------|
| <state> | <trigger> | <next> |

## Examples

<Code or config examples>

## Related Tasks and Code

| PL-### | Task | Path | Status |
|--------|------|------|--------|
| PL-001 | <task> | <path> | <done|in-progress|planned> |

## Remarks & Notes

- <note 1>
- <note 2>

## Tags

- `PL-001` — <what this tag covers>
- `category:<category>`

<!-- ar -->

## ملاحظات وإرشادات

- <Arabic note>

<!-- /ar -->

## Related

| Resource | Path |
|----------|------|
| <related doc> | /docs/en/<route> |
```

## Progress Table (to embed in progress-tracking docs)

| Tag | Status | Added | Not Added | Evidence | Last Verified |
|-----|--------|-------|-----------|----------|---------------|
| PL-001 | in-progress | `backend/urls.py` | `frontend/src/pages/` | `rg "path.*urls"` | 2026-12-20 |