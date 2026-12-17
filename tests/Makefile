.PHONY: help all core unit integration websites ctc structa scripts
PYTHON ?= ../.venv/bin/python

help:
	@echo "tests targets: all core unit integration websites ctc structa scripts"

all:
	cd .. && ./.venv/bin/python -m pytest tests

core:
	cd .. && ./.venv/bin/python -m pytest tests/core

unit:
	cd .. && ./.venv/bin/python -m pytest tests/unit

integration:
	cd .. && ./.venv/bin/python -m pytest tests/integration

websites: ctc structa

# Per-site website suites. The active per-site dirs under tests/websites/ are
# used when present; otherwise the whole website suite runs.
ctc:
	cd .. && ./.venv/bin/python -m pytest $(shell if [ -d tests/websites/structa-ctc ]; then echo tests/websites/structa-ctc; elif [ -d tests/websites ]; then echo tests/websites; else echo tests/unit; fi)

structa:
	cd .. && ./.venv/bin/python -m pytest $(shell if [ -d tests/websites/structa ]; then echo tests/websites/structa; elif [ -d tests/websites ]; then echo tests/websites; else echo tests/unit; fi)

scripts:
	$(MAKE) -C scripts $(filter-out $@,$(MAKECMDGOALS))

# Delegated subtargets are consumed by nested Makefiles.
.PHONY: list health containers production production-simple domains
list health containers production production-simple domains:
	@:
