# Intel Planning follow-up roadmap

**Status:** Maintained improvement register  
**Updated:** 2026-12-20  
**Policy:** A follow-up is closed only with acceptance evidence.

## Status definitions

- **Implemented, awaiting CI:** code is committed; CI has not confirmed it yet.
- **Blocked:** needs a user decision, external permission, or runtime unavailable here.
- **Open:** not implemented.
- **Deferred:** postponed with an explicit reason.

## Follow-up register

| ID | Priority | Status | Area | Outcome / remaining work |
|---|---|---|---|---|
| FU-001 | P0 | Partially verified; visibility decision blocked | Governance | Full-history Gitleaks scan passed on PR #3 (run 50668224625). GitHub still reports the repository as public. Confirm intended visibility before changing it; no visibility change was made. |
| FU-002 | P1 | Verified | Skill integrity | Canonical and bundled skills are byte-identical; CI comparison and regression test passed. |
| FU-003 | P1 | Verified | Python packaging | Clean wheel installation and intake/init/status smoke commands passed in CI. Source-checkout-only modes fail clearly when scripts are absent. |
| FU-004 | P1 | Implemented, awaiting CI | CLI correctness | ANALYZE forwarding fixed; PLAN/DESIGN/REFINE/AUTO dispatch corrected; EXECUTE validates PL-###. Focused dispatch tests added in this update. |
| FU-005 | P1 | Blocked | OpenCode runtime | Requires an actual supported OpenCode V2 host and clean test project. Typecheck and prompt tests are not a substitute. |
| FU-006 | P1 | Blocked | Reproducibility | A Bun-generated lockfile cannot safely be created in this GitHub-only execution environment. Generate bun.lock with the pinned Bun version, then change CI to bun install --frozen-lockfile. |
| FU-007 | P1 | Verified | Python matrix | Python 3.10, 3.11, and 3.12 matrix passed on PR #2 (run 50668098513). |
| FU-008 | P1 | Verified | Benchmarking | Versioned JSON Schema and JSONL validator tests passed. No measured records were fabricated; scorecard remains Not measured. |
| FU-009 | P2 | Verified | CLI docs | Regression test for documented skill-probe options passed. |
| FU-010 | P2 | Verified | Configuration | Config example validates against the schema in CI. |
| FU-011 | P2 | Partially verified | Accessibility | SVG title/description checks passed. Contrast and screen-reader review remain manual. |
| FU-012 | P2 | Verified | Contributor experience | Local Markdown link checker passed on CI. |
| FU-013 | P2 | Implemented, awaiting tag run | Release automation | Added tag-triggered wheel/sdist/plugin artifact build, SHA-256 manifest, build provenance attestation, and GitHub release upload. PyPI/npm publishing remains a maintainer-controlled action. |
| FU-014 | P3 | Deferred | Dashboard | Trend charts require real benchmark samples; no synthetic values will be used. |
| FU-015 | P3 | Deferred | Integrations | Additional hosts wait until the OpenCode adapter contract and runtime smoke test are stable. |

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

The benchmark validator expects maintainer-supplied JSONL records. Do not create synthetic data to make KPIs appear measured.\n\nThe core CI and wheel smoke tests passed on PR #2 (run 50668098513); the full-history Gitleaks scan passed on PR #3 (run 50668224625). The CLI dispatch tests in the current closeout PR remain awaiting CI.

## Closeout record

For every item, preserve status, owner, commit/PR, exact command or inspection, result, timestamp, and residual risk. If a check cannot run in the current environment, leave it blocked or awaiting CI rather than marking it verified.
