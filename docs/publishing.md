# Publishing

How to build and publish `intel-planning`.

## Prerequisites

```bash
python -m pip install --upgrade build twine
```

`build` and `twine` are release tools, not runtime dependencies.

## 1. Verify before building

```bash
# tests
PYTHONPATH=src python -m pytest -q

# style
ruff check .

# the package must import cleanly with no third-party packages
python -c "import sys; sys.path.insert(0, 'src'); import intel_planning; print(intel_planning.__version__)"
```

## 2. Build

```bash
rm -rf dist/ build/
python -m build
```

This produces `dist/intel_planning-<version>.tar.gz` and a wheel. `pyproject.toml`
uses `setuptools.build_meta`, so both artifacts are built from `src/`.

## 3. Inspect the artifacts

```bash
twine check dist/*
python -m zipfile -l dist/*.whl | head -40
```

Confirm the wheel contains:

```
intel_planning/__init__.py
intel_planning/cli.py
intel_planning/dashboard.py
intel_planning/config.py
intel_planning/config_schema.py
intel_planning/diagrams.py
intel_planning/discovery.py
intel_planning/options.py
intel_planning/predictive.py
intel_planning/tags.py
intel_planning/timeline.py
intel_planning/mcp/*.py
intel_planning/py.typed
```

The skill bundle (`SKILL.md`, `scripts/`, `references/`, `spec-template/`) is **not**
inside the wheel — it is installed by copying or by the skills registry. Publishing
the wheel does not install the skill.

## 4. Publish to TestPyPI first

```bash
python -m twine upload --repository testpypi dist/*
```

Then verify:

```bash
python -m pip install --index-url https://test.pypi.org/simple/ \
  --extra-index-url https://pypi.org/simple/ intel-planning
intel-planning --help
```

## 5. Publish to PyPI

```bash
python -m twine upload dist/*
```

## 6. Install the skill

The package and the skill are separate installs:

```bash
# package (CLI + Python API)
python -m pip install intel-planning

# skill (agent instructions + scripts)
git clone https://github.com/mammhoud/intel-planning.git
cp -r intel-planning ~/.agents/skills/intel-planning
```

`intel-planning` locates the skill scripts via `INTEL_PLANNING_SCRIPTS`, then
`~/.agents/skills/intel-planning/scripts`, then `.agents/skills/intel-planning/scripts`
in the current directory. Set `INTEL_PLANNING_SCRIPTS` if the skill lives elsewhere.

## 7. Tag the release

```bash
git tag -a v<version> -m "v<version>"
git push origin <branch> --tags
```

## Checklist

- [ ] `CHANGELOG.md` has a `## <version>` section
- [ ] `pyproject.toml` version and `__version__` match
- [ ] `pytest` passes
- [ ] `ruff check .` passes
- [ ] `twine check dist/*` passes
- [ ] TestPyPI install works and `intel-planning --help` runs
- [ ] Git tag pushed
