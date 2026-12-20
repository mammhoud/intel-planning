# Versioning

`intel-planning` follows [Semantic Versioning 2.0.0](https://semver.org/).

## What the version covers

The package version (`pyproject.toml` → `project.version`) covers **both** halves of the
repository, because they ship together:

| Surface | Versioned | Notes |
|---------|-----------|-------|
| Python package `intel_planning` | yes | Public API in `src/intel_planning/` |
| Skill bundle (`SKILL.md`, `scripts/`, `references/`, `assets/`) | yes | Installed by agents as one unit |
| `spec-template/` | yes | Breaking changes to a spec layout are breaking |
| `mcp/` presets | yes | Removing a preset id is breaking |

## Rules

- **MAJOR** — incompatible change to the package API, the spec directory layout, the
  `PL-###` tag contract, or removal of a skill mode.
- **MINOR** — new mode, new script, new preset, new optional field, new gate.
- **PATCH** — fixes, wording, lint rules that only add warnings, documentation.

## Tag contract

- Tags are `PL-###`, zero-padded to three digits.
- `PL-000` is reserved for plan-level remarks and must never be a task tag.
- Tags are append-only and unique **within a spec**. Numbers are never reused after
  a spec is closed.
- Tag ranges are per-spec; two specs may both use `PL-001`. Cross-spec collisions are
  reported by `scripts/cross_spec_tags.py` but are not errors.

## Release flow

1. Update `CHANGELOG.md` under a new `## X.Y.Z` heading.
2. Bump `project.version` in `pyproject.toml` and `__version__` in
   `src/intel_planning/__init__.py` (they must match).
3. Run `pytest` and `ruff check`.
4. Commit, then tag: `git tag -a vX.Y.Z -m "vX.Y.Z"`.
5. Push the branch and the tag.
6. Publish following [publishing.md](publishing.md).

## Compatibility promise

- Python `>=3.10` (see `requires-python`).
- Runtime is stdlib-only. `dev` extras add `pytest`, `ruff`, `build`, `jsonschema`.
- Scripts require `ripgrep` (`rg`) on `PATH`; `git` is optional and degrades gracefully.
