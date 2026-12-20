# Intel Planning follow-up roadmap

**Status:** Maintained improvement register  
**Updated:** 2026-12-20  
**Policy:** A follow-up is closed only with acceptance evidence. Completed follow-ups remain in Git history and CI runs.

## Status definitions

- **Implemented, awaiting CI:** code is committed; CI has not confirmed it yet.
- **Blocked:** needs a user decision, external permission, or runtime unavailable here.
- **Open:** not implemented.
- **Deferred:** postponed with an explicit reason.

## Follow-up register

| ID | Priority | Status | Area | Outcome / remaining work |
|---|---|---|---|---|
| FU-001 | P0 | Blocked | Governance | GitHub reports the repository as public. Confirm intended visibility before changing it. A trusted full-history secret scan is still required. |
| FU-002 | P1 | Implemented, awaiting CI | Skill integrity | CI byte-compares canonical and bundled skill files; regression test added. |
| FU-003 | P1 | Implemented, awaiting CI | Python packaging | Wheel-safe intake/init/status commands have a clean-install CI smoke test. Repository script modes clearly report source-checkout requirements. |
| FU-004 | P1 | Implemented, awaiting CI | CLI correctness | ANALYZE forwarding fixed; PLAN/DESIGN/REFINE/AUTO dispatch corrected; EXECUTE validates PL-###. |
| FU-005 | P1 | Blocked | OpenCode runtime | Requires an actual supported OpenCode V2 host and clean test project. Typecheck and prompt tests are not a substitute. |
| FU-006 | P1 | Blocked | Reproducibility | A Bun-generated lockfile cannot safely be created in this GitHub-only execution environment. Generate bun.lock with the pinned Bun version, then change CI to bun install --frozen-lockfile. |
| FU-007 | P1 | Implemented, awaiting CI | Python matrix | CI covers declared Python 3.10, 3.11, and 3.12 classifiers. |
| FU-008 | P1 | Implemented, awaiting CI | Benchmarking | Added versioned JSON Schema and JSONL validator. No measured records were fabricated; scorecard remains Not measured. |
| FU-009 | P2 | Implemented, awaiting CI | CLI docs | Added regression test for documented skill-probe options. |
| FU-010 | P2 | Implemented, awaiting CI | Configuration | Added config example/schema validation test. |
| FU-011 | P2 | Implemented, awaiting CI | Accessibility | Added SVG title/description checks. Contrast and screen-reader review remain manual. |
| FU-012 | P2 | Implemented, awaiting CI | Contributor experience | Added local Markdown link checker and CI invocation. |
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

After generating the Bun lockfile with the pinned Bun version, use:

```bash
bun install --frozen-lockfile
```

The benchmark validator expects maintainer-supplied JSONL records. Do not create synthetic data to make KPIs appear measured.

## Closeout record

For every item, preserve status, owner, commit/PR, exact command or inspection, result, timestamp, and residual risk. If a check cannot run in the current environment, leave it blocked or awaiting CI rather than marking it verified.

## Public repository governance

The repository is intentionally public. Before publishing releases, review the public README, license, contribution guide, security policy, and repository history for material that should not be public. Full-history secret scanning is a useful safeguard, not a substitute for human review.
