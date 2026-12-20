# Intel Planning follow-up roadmap

**Status:** Maintained improvement register  
**Updated:** 2026-12-20  
**Policy:** A follow-up is closed only with acceptance evidence.

## Status definitions

- **Verified:** implementation or governance state has supporting evidence.
- **Partially verified:** automated evidence exists, but a manual acceptance check remains.
- **Blocked:** requires an external runtime, permission, or environment unavailable in this execution.
- **Awaiting release event:** implementation is ready, but the required tag-triggered run has not happened.
- **Deferred:** postponed with an explicit reason.

## Follow-up register

| ID | Priority | Status | Area | Outcome / remaining work |
|---|---|---|---|---|
| FU-001 | P0 | Verified | Governance | GitHub repository API confirms `private=false` and `visibility=public` for `mammhoud/intel-planning`. Full-history Gitleaks scan passed on PR #3 and the main branch. Public visibility is the requested state. |
| FU-002 | P1 | Verified | Skill integrity | Canonical and bundled skills are byte-identical; CI comparison and regression test passed. |
| FU-003 | P1 | Verified | Python packaging | Clean wheel installation and intake/init/status smoke commands passed in CI. Source-checkout-only modes fail clearly when scripts are absent. |
| FU-004 | P1 | Verified | CLI correctness | Focused dispatch tests and the Python 3.10/3.11/3.12 CI matrix passed on PR #4. |
| FU-005 | P1 | Blocked | OpenCode runtime | Requires an actual supported OpenCode V2 host and clean test project. Typecheck and prompt tests are not a substitute. Run the documented host smoke checklist before claiming runtime compatibility. |
| FU-006 | P1 | Blocked | Reproducibility | A Bun-generated lockfile cannot safely be created in this GitHub-only execution environment. Generate `bun.lock` using the pinned Bun version, verify it with `bun install --frozen-lockfile`, then enable frozen installs in CI. Do not hand-author a lockfile. |
| FU-007 | P1 | Verified | Python matrix | Python 3.10, 3.11, and 3.12 matrix passed in CI. |
| FU-008 | P1 | Verified | Benchmarking | Versioned JSON Schema and JSONL validator tests passed. No measured records were fabricated; scorecard remains Not measured. |
| FU-009 | P2 | Verified | CLI docs | Regression test for documented skill-probe options passed. |
| FU-010 | P2 | Verified | Configuration | Config example validates against the schema in CI. |
| FU-011 | P2 | Partially verified | Accessibility | SVG title/description checks passed. Contrast and screen-reader review remain manual and require browser/assistive-technology review. |
| FU-012 | P2 | Verified | Contributor experience | Local Markdown link checker passed on CI. |
| FU-013 | P2 | Awaiting release event | Release automation | Tag-triggered wheel/sdist/plugin artifact build, SHA-256 manifest, build provenance attestation, and GitHub release upload are implemented. The workflow has not yet been exercised on a version tag. PyPI/npm publishing remains maintainer-controlled. |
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

After generating the Bun lockfile with the pinned Bun version, replace the plugin install command with:

```bash
bun install --frozen-lockfile
```

The benchmark validator expects maintainer-supplied JSONL records. Do not create synthetic data to make KPIs appear measured.

## Closeout record

For every item, preserve status, owner, commit/PR, exact command or inspection, result, timestamp, and residual risk. If a check cannot run in the current environment, leave it blocked or awaiting release event rather than marking it verified.

## Public repository governance

The repository is intentionally public. Before publishing releases, review the public README, license, contribution guide, security policy, and repository history for material that should not be public. The full-history secret scan is a useful safeguard, not a substitute for human review.
