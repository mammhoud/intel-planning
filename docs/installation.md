# Installation

Choose the installation surface that matches your use case.

## 1. OpenCode V2 plugin

Follow [02. OpenCode installation](02-opencode-installation.md). The repository-local plugin registers the skill and the `/intel-plan`, `/intel-review`, and `/intel-status` commands.

## 2. Portable agent skill

Copy the canonical root `SKILL.md` into the target agent's supported skill directory. The skill is host-neutral Markdown; host-specific commands and plugin features require a separate adapter.

## 3. Python package

Install from GitHub:

```bash
python -m pip install "git+https://github.com/mammhoud/intel-planning.git"
```

Development install:

```bash
git clone https://github.com/mammhoud/intel-planning.git
cd intel-planning
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check src scripts tests
```

Python 3.10+ is required. The package runtime uses the standard library; development dependencies are optional.

## 4. Distribution boundary

The Python wheel, skill bundle, and OpenCode plugin are separate artifacts. Installing the Python package does not automatically install the skill or plugin. Publishing and versioning details are in [07. Release readiness](07-release-readiness.md).
