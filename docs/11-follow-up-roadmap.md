# Intel Planning follow-up roadmap

**Status:** Open improvement register  
**Updated:** 2026-12-20  
**Policy:** Recommendations are not complete until acceptance criteria and verification evidence are recorded.

## Priority model

- **P0:** security, data loss, broken release or incorrect product claims.
- **P1:** blocks reliable installation, core workflows, or reproducible verification.
- **P2:** improves maintainability, usability, and contributor experience.
- **P3:** optional enhancements after core reliability.

## Follow-up register

| ID | Priority | Area | Follow-up | Acceptance criteria | Verification |
|---|---|---|---|---|---|
| FU-001 | P0 | Repository governance | Confirm intended public/private visibility and audit repository history for accidental secrets | Owner explicitly confirms visibility; secret scan clean | GitHub settings + secret scan |
| FU-002 | P1 | Skill integrity | Enforce root and bundled skill synchronization | CI fails when copies differ | Byte comparison test |
| FU-003 | P1 | Python packaging | Bundle required scripts/templates or clearly separate checkout-only commands | Clean wheel install has documented, passing supported commands | Build wheel, install in clean venv |
| FU-004 | P1 | CLI correctness | Fix or explicitly reject unsupported modes and validate argument forwarding | Every advertised mode has a test and truthful behavior | CLI integration tests |
| FU-005 | P1 | OpenCode runtime | Add a real OpenCode V2 host smoke test | Plugin loads, commands appear, each command runs without duplicate registration | Clean host test environment |
| FU-006 | P1 | Reproducibility | Commit Bun lockfile and use frozen install in CI | CI installs deterministically | `bun install --frozen-lockfile` |
| FU-007 | P1 | Python matrix | Test supported Python versions in CI | Matrix matches documented classifiers and minimum version | CI matrix |
| FU-008 | P1 | Benchmarking | Add validated benchmark records and reproducible calculation script | Scorecard is generated only from committed run evidence | JSONL schema + benchmark tests |
| FU-009 | P2 | Documentation | Generate CLI reference from parser/help output or test examples | Documented options match actual parser | CLI docs test |
| FU-010 | P2 | Configuration | Separate JSON Schema from a copy-ready configuration example | Schema validates example; names describe content | JSON Schema validation |
| FU-011 | P2 | Accessibility | Audit diagrams, colors, contrast, and text alternatives | Meaning is not color-only; SVG has title/description | Manual accessibility review |
| FU-012 | P2 | Contributor experience | Add docs contribution checklist and link checker | Broken relative links fail CI | Markdown link checker |
| FU-013 | P2 | Release automation | Add artifact manifest, checksums, and provenance notes | Release assets and checksums are reproducible | Release workflow |
| FU-014 | P3 | Dashboard | Add measured trend charts from benchmark records | Charts identify sample size, period, and source data | Snapshot/unit tests |
| FU-015 | P3 | Integrations | Evaluate additional agent hosts only after a tested adapter contract exists | Each host has separate compatibility and runtime tests | Host-specific integration suite |

## Recommended execution sequence

1. **Governance and trust:** resolve repository visibility intent and perform secret/history checks.
2. **Correctness:** CLI mode semantics, package resource boundary, skill synchronization, config schema/example.
3. **Reproducibility:** lockfiles, Python matrix, wheel install, OpenCode host smoke test.
4. **Evidence:** benchmark schema, raw records, calculation scripts, and scorecard generation.
5. **Usability:** link checking, contributor guide, accessible diagrams, and docs examples.
6. **Optional extensions:** dashboard trends and additional host integrations.

## Decision log

| Date | Decision | Rationale | Owner | Evidence |
|---|---|---|---|---|
| 2026-12-20 | Historical KPI actuals are not published as current measurements | No raw benchmark records were found to substantiate the values | Maintainer | KPI documentation review |
| 2026-12-20 | AUTO is documented as partial orchestration | Current implementation runs discovery, lint, and design only | Maintainer | `scripts/intel-plan.py` inspection |
| 2026-12-20 | Root skill is the canonical source | Prevent divergent agent behavior between distributions | Maintainer | Skill synchronization contract |

## Closeout template

For each FU item, record:

- **Status:** open / in-progress / blocked / verified / deferred.
- **Owner:** responsible maintainer.
- **Change:** commit or pull request.
- **Acceptance evidence:** tests, logs, or reviewed artifacts.
- **Residual risk:** what remains unknown.
- **Verified at:** date and commit SHA.

Do not close an item because a document mentions it. Close it only when the acceptance criteria are met.
