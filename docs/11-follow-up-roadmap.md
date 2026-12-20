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
| FU-001 | P0 | Blocked | Governance | GitHub reports the repository as public. Confirm intended visibility before changing it. A full-history Gitleaks workflow is now configured; its result must pass before this item can close. |
| FU-002 | P1 | Verified | Skill integrity | Canonical and bundled skill files byte-match; CI synchronization check passed on the merged change. |
| FU-003 | P1 | Verified | Python packaging | Clean-install wheel smoke test passed in the Python 3.10 CI job. Repository script modes report source-checkout requirements. |
| FU-004 | P1 | Verified | CLI correctness | ANALYZE forwarding, mode dispatch and EXECUTE tag validation passed the CI regression suite. |
| FU-005 | P1 | Blocked | OpenCode runtime | Requires an actual supported OpenCode V2 host and clean test project. Typecheck and prompt tests are not a substitute. |
| FU-006 | P1 | Blocked | Reproducibility | A Bun-generated lockfile cannot safely be created in this GitHub-only execution environment. Generate bun.lock with the pinned Bun version, then change CI to bun install --frozen-lockfile. |
| FU-007 | P1 | Verified | Python matrix | Python 3.10, 3.11 and 3.12 test, lint, synchronization and link-check jobs passed. |
| FU-008 | P1 | Implemented | Benchmarking | Versioned JSON Schema and JSONL validator are implemented and tested. No measured records were fabricated; scorecard remains Not measured. |
| FU-009 | P2 | Verified | CLI docs | Regression test for documented skill-probe options passed in CI. |
| FU-010 | P2 | Verified | Configuration | Config example/schema validation passed in CI. |
| FU-011 | P2 | Partially verified | Accessibility | Automated SVG title/description checks passed. Contrast and screen-reader review remain manual. |
| FU-012 | P2 | Verified | Contributor experience | Local Markdown link checker passed on the merged change. |
| FU-013 | P2 | Implemented, awaiting tag run | Release automation | Added tag-triggered wheel/sdist/plugin artifact build, SHA-256 manifest, build provenance attestation, and GitHub release upload. PyPI/npm publishing remains a maintainer-controlled action. |
| FU-014 | P3 | Deferred | Dashboard | Trend charts require real benchmark samples; no synthetic values will be used. |
| FU-015 | P3 | Deferred | Integrations | Additional hosts wait until the OpenCode adapter contract and runtime smoke test are stable. |
| FU-016 | P1 | Verified | Deprecation intelligence | Lifecycle/date/replacement/removal-evidence checks, regression tests, lifecycle guide and plan-template contract merged; Python CI passed. Cross-plan discovery remains a documented repository-wide review step. |
| FU-017 | P1 | Verified | Project lens and role delegation | Environment lenses, evidence confidence, role catalogue, L1-L4 levels, file-family ownership and delegation contract merged; documentation and CI checks passed. |
| FU-018 | P2 | Verified | Attribute-driven workflows and prompt efficiency | Workflow matrix, reusable lenses, tag taxonomy, attribute-change invalidation rules and cost-aware prompt guidance merged; docs link and skill-sync checks passed. |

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

The benchmark validator expects maintainer-supplied JSONL records. Do not create synthetic data to make KPIs appear measured.

## Closeout record

For every item, preserve status, owner, commit/PR, exact command or inspection, result, timestamp, and residual risk. If a check cannot run in the current environment, leave it blocked or awaiting CI rather than marking it verified.
