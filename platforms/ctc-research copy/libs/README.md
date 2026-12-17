# `libs/` — shared workspace libraries

This directory marks the workspace root: `configs/settings/conf.py` resolves
`WORKSPACE_DIR` to the nearest ancestor that owns `libs/`, and the backend
`Makefile` puts `libs/django-fusion/src` on `PYTHONPATH`.

In a full monorepo checkout the shared packages are vendored here:

```text
libs/
└── django-fusion/          # django_fusion source (+ its own AGENTS.md)
```

In this solo-dev checkout `django_fusion` is consumed from the shared
workspace install (the virtualenv's editable path install), so the directory
is kept as the layout marker rather than a second copy of the package.
