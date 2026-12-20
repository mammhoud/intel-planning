# 07. Release readiness

## 7.1 Distribution artifacts

| Artifact | Source | Publish independently? |
|---|---|---|
| Python package | `pyproject.toml`, `src/intel_planning/` | Yes |
| Portable agent skill | `SKILL.md` | Yes, via skill registry or repository copy |
| OpenCode V2 plugin | `packages/opencode-plugin/` | Yes, as an OpenCode plugin package |
| Spec template | `spec-template/` | Copy or bundle |
| Documentation | `docs/` | Repository/site |

Publishing the Python wheel does not publish or install the skill or OpenCode plugin.

## 7.2 Local validation

Python package:

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check src scripts tests
intel-planning profiles
intel-planning tune docs/plans/specs/<feature>/plan.md --profile strict --require-heading "Requirements" --require-heading "Verification" --report .intel-planning/tuning-report.json
intel-planning evidence snapshot --repo-root . --paths <verified-source-paths> --output .intel-planning/evidence.json
intel-planning evidence verify --repo-root . --manifest .intel-planning/evidence.json
python -m build
```

OpenCode plugin:

```bash
cd packages/opencode-plugin
bun install
bun run typecheck
bun test
```

Host integration:

1. Install the plugin into a clean OpenCode V2 environment.
2. Confirm skill and command registration.
3. Exercise all commands.
4. Verify no source writes occur during planning.
5. Verify normal permissions still gate execution.
6. Restart/reload and confirm no duplicate registrations or stale skill content.

Evidence and project memory:

```python
from intel_planning.evidence import read_manifest
from intel_planning.memory import ProjectMemory

manifest = read_manifest(".intel-planning/evidence.json")
memory = ProjectMemory()
memory.remember_from_manifest(
    "Document the reviewed implementation decision",
    "Link the decision to the exact source evidence.",
    manifest,
    tags=["release-review"],
)
assert memory.verify()[0]
assert memory.verify_against_manifest(".", manifest)[0]
```

Only reuse a stored decision after its memory chain and referenced source manifest verify against the current checkout. Hash matches do not replace tests, independent review, or release approval.

## 7.3 Release checklist

- [ ] Root Python version and package version agree.
- [ ] Skill version and plugin package version are documented.
- [ ] Changelog describes user-visible changes.
- [ ] README links and install instructions are tested.
- [ ] Python tests, Ruff, plugin typecheck, and Bun tests pass.
- [ ] Result-tuning profiles and CLI are covered by tests; tuned artifacts are reviewed and original files preserved.
- [ ] OpenCode V2 host smoke test passes on the documented version.
- [ ] Screenshots are captured from a real runtime and labelled with host/version.
- [ ] Wheel and plugin package contents are inspected.
- [ ] No credentials, local paths, or unlicensed assets are included.
- [ ] Release tag and checksums are created.
- [ ] PyPI/npm publication is performed only after explicit maintainer approval.

## 7.4 Automated GitHub release artifacts

Pushing a version tag matching `v*` triggers `.github/workflows/release-artifacts.yml`. The workflow builds Python wheel and source distributions, packages the OpenCode plugin, generates `SHA256SUMS.txt`, attests the build provenance, and attaches artifacts to a GitHub Release. It does not publish to PyPI or npm. Review the tag, package contents, and release notes before creating a version tag.

## 7.5 Current release state

The adapter source and documentation are present in the repository, but a green CI run and a clean OpenCode host smoke test are required before calling the plugin production-verified. Do not publish or tag a stable release solely because files exist.
