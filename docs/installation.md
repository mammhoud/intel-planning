# Installation

Install directly from GitHub:

```bash
python -m pip install "git+https://github.com/mammhoud/intel-planning.git"
```

Clone for development:

```bash
git clone https://github.com/mammhoud/intel-planning.git
cd intel-planning
python -m pip install -e ".[dev]"
pytest
```

Pin a tagged version by adding @vX.Y.Z to the Git URL. A tag must exist before it can be installed.
