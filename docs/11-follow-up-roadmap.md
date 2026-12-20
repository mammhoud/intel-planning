# Intel Planning follow-up roadmap

**Status:** Open work only  
**Updated:** 2026-12-20  
**Policy:** Completed and verified follow-ups are removed from this active register. Their implementation and evidence remain in Git history and CI runs.

## Status definitions

- **Partially verified:** automated evidence exists, but a manual acceptance check remains.
- **Blocked:** requires an external runtime, permission, or environment unavailable in this execution.
- **Awaiting release event:** implementation is ready, but the required tag-triggered run has not happened.
- **Deferred:** postponed with an explicit reason.

## Open follow-up register

| ID | Priority | Status | Area | Remaining work |
|---|---|---|---|---|
| FU-005 | P1 | Blocked | OpenCode runtime | Requires an actual supported OpenCode V2 host and clean test project. Typecheck and prompt tests are not a substitute. Run the documented host smoke checklist before claiming runtime compatibility. |
| FU-006 | P1 | Blocked | Reproducibility | Generate `bun.lock` using the pinned Bun version, verify it with `bun install --frozen-lockfile`, then enable frozen installs in CI. Do not hand-author a lockfile. |
| FU-011 | P2 | Partially verified | Accessibility | SVG title/description checks passed. Complete manual contrast and screen-reader review using a browser and assistive technology. |
| FU-013 | P2 | Awaiting release event | Release automation | Run the tag-triggered wheel/sdist/plugin artifact build, SHA-256 manifest, build provenance attestation, and GitHub release upload using an approved version tag. PyPI/npm publishing remains maintainer-controlled. |
| FU-014 | P3 | Deferred | Dashboard | Collect real benchmark samples before building trend charts. Do not use synthetic values. |
| FU-015 | P3 | Deferred | Integrations | Add additional hosts only after the OpenCode adapter contract and runtime smoke test are stable. |

## Verification commands

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check src scripts tests
python scripts/check_markdown_links.py --root .
python scripts/validate_benchmarks.py benchmarks/runs.jsonl
python -m build

cd packages/opencode-plugin
bun install
bun run typecheck
bun test
```

After generating the Bun lockfile with the pinned Bun version, use:

```bash
bun install --frozen-lockfile
```

The benchmark validator expects maintainer-supplied JSONL records. Do not create synthetic data to make KPIs appear measured.

## Completion policy

Completed follow-ups are intentionally omitted from this active list. Their implementation, pull requests, commits, and CI evidence remain available in GitHub history. Reopen a completed item only when a regression or new requirement is identified.

## Public repository governance

The repository is intentionally public. Before publishing releases, review the public README, license, contribution guide, security policy, and repository history for material that should not be public. Full-history secret scanning is a useful safeguard, not a substitute for human review.
