# Contributing

## Setup
```bash
git clone https://github.com/mammhoud/intel-planning.git
cd intel-planning
python -m pip install -e ".[dev]"
pytest
```

## Workflow
1. Open or locate an issue.
2. Create a focused branch such as feat/short-name or fix/short-name.
3. Add tests for behaviour changes.
4. Update docs and CHANGELOG.md.
5. Run pytest and ruff check src tests.
6. Open a pull request.

## Standards
- Support Python 3.10+.
- Use type hints and Python docstrings for public APIs.
- Prefer standard-library runtime dependencies.
- Keep output deterministic where possible.
- Label heuristic forecasts clearly and never claim unverified results.
- Do not commit secrets, credentials, generated caches, or private user data.

## Versioning
Use Semantic Versioning. MAJOR means breaking changes, MINOR means backward-compatible features, PATCH means fixes. Update the changelog and package version before tagging.

## Pull request checklist
- [ ] Scope and rationale are clear.
- [ ] Tests added or updated.
- [ ] Tests pass.
- [ ] Documentation and changelog updated.
- [ ] No secrets or generated artifacts included.

Report vulnerabilities privately using GitHub's security reporting feature, not public issues.
