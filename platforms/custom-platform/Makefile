# custom-platform (formerly structa-main) — project-level orchestration (frontend + backend)
# Runtime identity (containers, images, DJANGO_SITE) remains structa-main; paths are canonical at Clients/custom-platform.
# Usage: make dev | make build | make check | make deploy-local | make deploy-production
#
# Deployment is explicit: local uses docker-compose.override.yml and publishes
# localhost ports; production uses the base Compose file and expects the root
# deployment environment. Neither target removes volumes or runs destructive
# cleanup commands.

NODE_BIN := $(shell ls -d $(HOME)/.nvm/versions/node/v22.* 2>/dev/null | sort -V | tail -1)/bin
export PATH := $(NODE_BIN):$(PATH)

UV_BIN := $(shell which uv 2>/dev/null || (test -x $(HOME)/.local/bin/uv && echo $(HOME)/.local/bin/uv) || echo /root/.local/bin/uv)
# Python dependencies come from the workspace pyproject/venv — the ONE
# sanctioned outside dependency (the .venv packages exception). Everything
# else in this project is self-contained.
UV := $(UV_BIN) --project ../..
UV_RUN := $(UV) run

# ── Project-local env file (self-containment) ────────────────────────
# Compose reads ./.env from THIS directory. On first run it is bootstrapped
# once from the legacy workspace ../../.env (migration shim only — after
# that no path outside this project is read).
ENV_FILE := .env

define ensure_env
	@if [ ! -f $(ENV_FILE) ]; then \
		if [ -f ../../.env ]; then \
			echo "Bootstrapping ./$(ENV_FILE) from the legacy workspace .env (one-time migration)."; \
			cp ../../.env $(ENV_FILE); \
		else \
			echo "Missing ./$(ENV_FILE); copy .env.example and set local values first."; exit 1; \
		fi; \
	fi
endef

.PHONY: help install dev dev-local build build-prod preview check css clean e2e \
        install-assets build-assets build-assets-dev skeleton-manifest \
        config-show config-check config-front front-config back-config \
        contract contract-check fragments \
        deploy-local deploy-production validate-local validate-production \
        compose-local compose-production \
        backend-help backend-dev backend-check backend-migrate backend-seed backend-test \
        backend-superuser backend-shell backend-collectstatic superuser clean-unused \
        parity

help:
	@echo "custom-platform (structa-main) — frontend (Astro) + backend (Django/Wagtail)"
	@echo "  Build:    make build (full) | build-prod | css"
	@echo "  Assets:   make install-assets | build-assets | build-assets-dev"
	@echo "  Skeleton: make skeleton-manifest"
	@echo "  Config:   make config-show | config-check | config-front   (config cascade, static plan, frontend wire)"
	@echo "  Contract: make contract | contract-check                      (HTMX fragment options/args/context)"
	    @echo "  Dev:      make dev | dev-local | preview | check"
	@echo "  Parity:   make parity                                    (Django vs Astro text nodes; both servers up)"
	@echo "  Clean:    make clean"
	@echo "  Local:    make dev-local                        (backend :8074 + frontend :3000)"
	@echo "  Backend:  make backend-help | backend-dev | backend-check | backend-migrate | backend-seed | backend-test | backend-superuser | backend-shell | backend-collectstatic"
	@echo "  Deploy:   make validate-local | deploy-local | validate-production | deploy-production"

# ── Frontend (Astro) ───────────────────────────────────────────────
install:
	cd frontend && npm install

dev:
	cd frontend && npm run dev

# Local dev stack — backend (Django :8074) + frontend (Astro :3000) running
# together. Backend is backgrounded to a log; the foreground process is the
# frontend dev server (Ctrl-C tears the foreground down; the backend is a child
# of make and is taken down with it).
dev-local:
	$(MAKE) -C backend dev > /tmp/structa-backend-dev.log 2>&1 &
	@cd frontend && npm run dev

build: install-assets build-assets css
	cd frontend && npm run build

# Full production build — same as `build` but explicit for CI pipelines
build-prod: build

# Compile the shared design system (frontend/src/styles/globals.css) into
# the backend-served assets/static/css/fusion.css. globals.css declares
# @source for the Django templates, so the backend render gets the same
# Tailwind utilities + components as the Astro build. Committed to git so
# fresh clones and the Django render always have the compiled stylesheet.
css:
	cd frontend && npx @tailwindcss/cli -i src/styles/globals.css -o ../assets/static/css/fusion.css --minify

preview:
	cd frontend && npm run preview

# Full project check — config cascade + frontend (Astro) + backend (Django).
check: config-check
	cd frontend && npm run check
	$(MAKE) -C backend check

e2e:
	@echo "The Django backend and Astro dev server must be running before this browser smoke test."
	cd frontend && npm run test:e2e

# Both roads must render the same text. Needs :8074 (backend) and :3000 (frontend) up.
parity: ## Compare Django and Astro page text (text nodes) for drift
	@echo "Requires the backend on :8074 and the Astro dev server on :3000."
	@$(UV_RUN) python scripts/parity_check.py $(PARITY_ARGS)

clean:
	cd frontend && rm -rf dist .astro node_modules
	rm -rf backend/assets/static/bundles node_modules

# Everything generated: frontend build outputs + caches (source untouched).
clean-unused: clean
	@echo "🧹 Removing caches and logs (source untouched)..."
	@find . -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name '.pytest_cache' -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name '.ruff_cache' -exec rm -rf {} + 2>/dev/null || true
	@rm -rf logs 2>/dev/null || true
	@echo "✅ clean-unused complete"

# ── Config Cascade (YAML defaults + .env) ──────────────────────────
# Merges shared Env YAML (Clients/configs/Env) → configs/*.yml →
# Env/_site.yml → .env → environment variables (highest). See configs/README.md
# and docs/guides/config-cascade.md for the full contract.
config-show: ## Print the merged config + resolved front/back views + static plan
	@$(UV_RUN) python -c "from pathlib import Path; from django_fusion.config.project import load_config, staticfiles_plan; root = Path('.').resolve(); c = load_config(root); print('PROJECT CONFIG —', c.get('SITE.name', 'structa-main'), '| env:', c.env); [print(f'  {k}: {v}') for k in ('DEBUG', 'ALLOWED_HOSTS', 'PORT', 'FRONTEND_PORT', 'FUSION_RENDER_FIRST', 'SITE_DOMAIN', 'DOMAIN_NAME') if (v := c.get(k)) is not None]; print('  SITE:', c.section('SITE') or {}); print('  ADMIN:', c.section('ADMIN') or {}); print('  CSS_PANEL:', c.section('CSS_PANEL') or {}); print('  DATABASE (type-wired; password resolves from .env, never shown):', c.section('DATABASE') or {}); print('  resolved back (http://localhost:8074):'); [print(f'    {k}: {v}') for k, v in c.resolve('http://localhost:8074', 'back').get('SITE', {}).items()]; print('  resolved front (http://localhost:3000):'); [print(f'    {k}: {v}') for k, v in c.resolve('http://localhost:3000', 'front').get('SITE', {}).items()]; print(); print(staticfiles_plan(root, overrides=c.section('STATIC')).render())"

config-check: ## Validate required identity + database keys resolve from the config
	@$(UV_RUN) python -c "from django_fusion.config.project import load_config; c = load_config('.'); req = {'SITE.name': 'structa-main', 'SITE.primary_domain': 'custom-platform', 'SITE.domains': 'custom-platform', 'ADMIN.panel_path': '/admin/', 'DATABASE.type': 'sqlite|postgres', 'DATABASE.sqlite.name': 'db path or name', 'DATABASE.postgres.name': 'db name (from .env)'}; missing = [k for k, _ in req.items() if not c.get(k)]; print('CONFIG CHECK — OK ✅' if not missing else f'CONFIG CHECK — MISSING: {missing}'); raise SystemExit(1 if missing else 0)"

# Wires the project config cascade into the Astro frontend: dumps the merged
# identity/admin/css-panel sections to frontend/src/config/site-config.json, which
# the Astro module frontend/src/config/project.ts reads. Regenerate after any
# edit to configs/*.yml or .env (env vars are NOT baked — they stay runtime).
config-front: ## Generate frontend/src/config/site-config.json from the config cascade
	@$(UV_RUN) python -c "from pathlib import Path; import json; from django_fusion.config.project import load_config; c = load_config('.'); data = {k: c.section(k) for k in ('SITE', 'ADMIN', 'CSS_PANEL', 'STATIC') if c.section(k)}; data.update({k: c.get(k) for k in ('DEBUG', 'FUSION_RENDER_FIRST', 'FRONTEND_PORT') if c.get(k) is not None}); out = Path('frontend/src/config/site-config.json'); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n'); print('✅ wrote', out)"

# Delegation alias — front/back config targets.
front-config: config-front ## Alias for config-front
back-config: config-show ## Alias for config-show (backend view)

# ── Explicit Compose workflows ─────────────────────────────────────
# Local development loads the override so backend/frontend are published on
# localhost:8074/:3000 and Django debug is enabled by the overlay. Compose
# does not search above cwd, so the env file is passed explicitly — the
# project-local ./.env (bootstrapped once from the legacy workspace path by
# ensure_env, then self-contained).
compose-local:
	$(ensure_env)
	docker compose --env-file $(ENV_FILE) -f docker-compose.yml -f docker-compose.override.yml config -q

deploy-local: compose-local
	$(ensure_env)
	docker compose --env-file $(ENV_FILE) -f docker-compose.yml -f docker-compose.override.yml up -d --build --remove-orphans

# Production deliberately omits docker-compose.override.yml. Compose reads
# the project-local env through the explicit env-file path so invoking this
# target from the project directory has the same contract everywhere.
compose-production:
	$(ensure_env)
	docker compose --env-file $(ENV_FILE) -f docker-compose.yml config -q

deploy-production: compose-production
	docker compose --env-file $(ENV_FILE) -f docker-compose.yml up -d --build --remove-orphans

validate-local:
	$(ensure_env)
	docker compose --env-file $(ENV_FILE) -f docker-compose.yml -f docker-compose.override.yml config -q
	@echo "Custom Platforms Main local Compose configuration is valid"

validate-production:
	$(ensure_env)
	docker compose --env-file $(ENV_FILE) -f docker-compose.yml config -q
	@echo "Custom Platforms Main production Compose configuration is valid"

# ── Fragment contract (HTMX navigation) ────────────────────────────
# One declaration of every page fragment (apps/handlers/fragments.py):
# endpoint, swap options, URL args and guaranteed context keys. `contract`
# prints it, `contract-check` fails on drift (missing templates / bad args)
# and is wired into the backend `check` target. GET /apis/fragments/ serves
# the same payload to the Astro shell.
contract: ## Print the HTMX fragment contract
	$(MAKE) -C backend contract

contract-check: ## Validate the HTMX fragment contract (CI gate)
	$(MAKE) -C backend contract-check

# Alias — the payload is the same one served at /apis/fragments/.
fragments: contract ## Alias for contract

# ── Superuser (createsuperuser) ────────────────────────────────────
# Interactive by default; non-interactive when DJANGO_SUPERUSER_EMAIL and
# DJANGO_SUPERUSER_PASSWORD are set in the environment (see backend/Makefile).
superuser: ## Create a Django superuser (delegates to the backend Makefile)
	$(MAKE) -C backend superuser

# ── Local Documentation (project docs/) ────────────────────────────
# Operates on this project's markdown docs in ./docs/
docs-check: ## Check local docs for broken links (requires markdown-link-check)
	@command -v markdown-link-check >/dev/null 2>&1 || { echo "Install: npm i -g markdown-link-check"; exit 1; }
	@find docs -name "*.md" -exec markdown-link-check {} \;

docs-serve: ## Serve local docs with a simple markdown preview (requires grip)
	@command -v grip >/dev/null 2>&1 || { echo "Install: pip install grip"; exit 1; }
	@grip docs/README.md --port 6419

docs-clean: ## Clean any generated local docs artifacts
	@rm -rf docs/.preview docs/html 2>/dev/null; echo "Local docs cleaned"

# ── Global Documentation (central Docus at ../../docs/) ────────────
# Delegates to the central Docus site at the workspace root.
global-docs-build: ## Build the central Docus documentation site
	$(MAKE) -C ../../docs build

global-docs-check: ## Validate central Docus configuration and locale sources
	$(MAKE) -C ../../docs check

global-docs-serve: ## Run the central Docus development server locally
	$(MAKE) -C ../../docs serve

global-docs-deploy: ## Build the central Docus image (docs/Dockerfile)
	$(MAKE) -C ../../docs deploy

global-docs-install: ## Install central Docus dependencies
	$(MAKE) -C ../../docs install

global-docs-preview: ## Preview the generated central Docus server output
	$(MAKE) -C ../../docs preview

global-docs-clean: ## Remove generated central Docus output
	$(MAKE) -C ../../docs clean

# Extends the vendored webpack/base.config.js — see webpack/structa-landing.config.js
install-assets:
	npm install

build-assets: skeleton-manifest
	npx webpack --config webpack/structa-landing.config.js --mode=production

build-assets-dev:
	npx webpack --config webpack/structa-landing.config.js --mode=development

# ── Skeleton Manifest ──────────────────────────────────────────────
# Runs the Django management command to produce a static JSON manifest
# consumed by the Astro frontend (SkeletonBridge.astro). Depends on
# webpack having been run first so the manifest can resolve CSS/JS deps.
skeleton-manifest:
	$(MAKE) -C backend skeleton-manifest

# ── Backend (Django + Wagtail) ─────────────────────────────────────
# backend-<target> delegates to the backend Makefile (same target name), so
# `make backend-superuser` → `make -C backend superuser`, etc.
backend-help backend-dev backend-check backend-migrate backend-seed backend-test \
backend-superuser backend-shell backend-collectstatic:
	$(MAKE) -C backend $(@:backend-%=%)
