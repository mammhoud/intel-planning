# operit-custom-platform — project-level orchestration
# Usage: make up | make down | make build | make logs | make check | make test

PROJECT := operit-custom-platform

# ── Config cascade (YAML defaults + .env) ──────────────────────────
# Merges shared Env YAML (Clients/operit-custom-platform/configs/Env) → configs/*.yml →
# Env/_site.yml → .env → environment variables (highest). See configs/README.md.
UV_BIN := $(shell which uv 2>/dev/null || (test -x $(HOME)/.local/bin/uv && echo $(HOME)/.local/bin/uv) || echo /root/.local/bin/uv)
UV := $(UV_BIN) --project ../..
UV_RUN := $(UV) run

# Root .env carries POSTGRES_PASSWORD, REDIS_PASSWORD, and per-site DB names.
# Docker Compose auto-loads a .env from the CWD (this directory), but the
# shared secrets live three levels up. Pass it explicitly so interpolation of
# ${VAR:?...} required-variable syntax in docker-compose.yml doesn't abort.
ROOT_ENV := ../../.env
DC := docker compose --env-file $(ROOT_ENV)
# Worker + scheduler live in docker-compose.tools.yml (standalone stack); the
# main compose includes backend + frontend. Merge both for full-stack ops.
DC_ALL := $(DC) -f docker-compose.yml -f docker-compose.tools.yml

# Colors
CYAN := \033[0;36m
GREEN := \033[0;32m
NC := \033[0m

.PHONY: help dev stop check test run-dev migrate collectstatic shell \
        frontend-dev frontend-build frontend-check config-show config-check \
        build up down logs restart front-logs back-logs worker-logs status \
        clean-docker rebuild-backend rebuild-frontend clean clean-unused \
        install-assets build-assets build-assets-dev assets-full skeleton-manifest redeploy

help:
	@echo "$(PROJECT) — Django/Wagtail + Astro medical research center"
	@echo "  Checks:  make check | test"
	@echo "  Config:  make config-show | config-check   (config cascade + static-files plan)"
	@echo "  Dev:     make dev   (backend :$(BACKEND_PORT) + frontend :$(FRONTEND_PORT))"
	@echo "           make run-dev | frontend-dev   (run each on its own)"
	@echo "  Docker:  make build | up | down | logs | restart | status"
	@echo "  Redeploy: make redeploy   (front + back + worker + scheduler)"
	@echo "  Assets:  make install-assets | build-assets | build-assets-dev | assets-full"
	@echo "  Skeleton: make skeleton-manifest"
	@echo "  Clean:   make clean | clean-docker"

# ── Local dev: backend + frontend in one command ───────────────────────
# The site keeps its own venv (backend/.venv) because django-fusion and
# Wagtail versions here differ from the workspace-wide environment.
BACKEND_PY := $(abspath backend/.venv/bin/python)
# 5071/3003 keep this stack off operit-custom-platform's 5070/3002 so both can run.
BACKEND_PORT ?= 5071
FRONTEND_PORT ?= 3003

# Node toolchain: make runs through /bin/sh, which does not source the shell
# profile nvm hooks into, so fall back to the newest nvm-installed toolchain.
NPM_BIN := $(shell command -v npm 2>/dev/null || ls -d $(HOME)/.nvm/versions/node/*/bin/npm 2>/dev/null | sort -V | tail -n 1)
NODE_BIN := $(dir $(NPM_BIN))

# Run the Django dev server and the Astro dev server together; Ctrl+C stops
# both. The frontend is given the local API so pages render seeded data.
dev:
	@test -x "$(BACKEND_PY)" || { echo "backend/.venv missing — run: cd backend && uv sync"; exit 1; }
	@echo "Backend  → http://127.0.0.1:$(BACKEND_PORT)/"
	@echo "Frontend → http://127.0.0.1:$(FRONTEND_PORT)/"
	@test -x "$(NPM_BIN)" || { echo "npm not found — install Node or set NPM_BIN"; exit 1; }
	@set -e; trap 'kill 0' INT TERM EXIT; \
	( cd backend && DEBUG=true DJANGO_SITE=operit-custom-platform $(BACKEND_PY) manage.py runserver 127.0.0.1:$(BACKEND_PORT) ) & \
	( cd frontend && PATH=$(NODE_BIN):$$PATH PUBLIC_BUILD_API_URL=http://127.0.0.1:$(BACKEND_PORT) PUBLIC_SITE_URL=http://127.0.0.1:$(FRONTEND_PORT) \
		$(NPM_BIN) run dev -- --port $(FRONTEND_PORT) --host 127.0.0.1 ) & \
	wait

stop:
	@for port in $(BACKEND_PORT) $(FRONTEND_PORT); do \
		pids=$$(lsof -tiTCP:$$port -sTCP:LISTEN 2>/dev/null); \
		if [ -n "$$pids" ]; then kill $$pids; fi; \
	done; echo "stopped dev servers"

# ── Backend / frontend command delegation ──────────────────────────────
check:
	$(MAKE) -C backend check

test:
	$(MAKE) -C backend test

run-dev:
	$(MAKE) -C backend dev

migrate:
	$(MAKE) -C backend migrate

collectstatic:
	$(MAKE) -C backend collectstatic

shell:
	$(MAKE) -C backend shell

frontend-dev:
	cd frontend && PATH=$(NODE_BIN):$$PATH $(NPM_BIN) run dev

frontend-build:
	cd frontend && PATH=$(NODE_BIN):$$PATH $(NPM_BIN) run build

frontend-check:
	cd frontend && PATH=$(NODE_BIN):$$PATH $(NPM_BIN) run check

# ── Config cascade (merged YAML + .env + env) ───────────────────────
# Run through the site's own venv: its django-fusion tracks the YAML +
# dotenv loader this project relies on, while the workspace env may lag.
config-show: ## Print the merged config + resolved front/back views + static plan
	@$(BACKEND_PY) -c "from pathlib import Path; from django_fusion.config.project import load_config, staticfiles_plan; root = Path('.').resolve(); c = load_config(root); print('PROJECT CONFIG —', c.get('SITE.name', 'operit-custom-platform'), '| env:', c.env); [print(f'  {k}: {v}') for k in ('DEBUG', 'ALLOWED_HOSTS', 'PORT', 'FRONTEND_PORT', 'FUSION_RENDER_FIRST', 'SITE_DOMAIN', 'DOMAIN_NAME') if (v := c.get(k)) is not None]; print('  SITE:', c.section('SITE') or {}); print('  ADMIN:', c.section('ADMIN') or {}); print('  CSS_PANEL:', c.section('CSS_PANEL') or {}); print('  resolved back (https://structa.cloud):'); [print(f'    {k}: {v}') for k, v in c.resolve('https://operit-custom-platform-research.com', 'back').get('SITE', {}).items()]; print(); print(staticfiles_plan(root, overrides=c.section('STATIC')).render())"

config-check: ## Validate required identity keys resolve from the config
	@$(BACKEND_PY) -c "from django_fusion.config.project import load_config; c = load_config('.'); req = {'SITE.name': 'operit-custom-platform', 'SITE.primary_domain': 'structa.cloud', 'SITE.domains': 'structa.cloud', 'ADMIN.panel_path': '/admin/'}; missing = [k for k, _ in req.items() if not c.get(k)]; print('CONFIG CHECK — OK ✅' if not missing else f'CONFIG CHECK — MISSING: {missing}'); raise SystemExit(1 if missing else 0)"

# ── Webpack Asset Build (Django-side SCSS/JS) ─────────────────────────
# Extends webpack/base.config.js — see webpack/operit-custom-platform.config.js
install-assets:
	npm install

build-assets: skeleton-manifest
	npx webpack --config webpack/operit-custom-platform.config.js --mode=production

build-assets-dev:
	npx webpack --config webpack/operit-custom-platform.config.js --mode=development

# ── One-step asset pipeline ─────────────────────────────────────────
# Install npm deps, rebuild the Django webpack bundles, then collect
# everything into the shared static tree in a single invocation.
assets-full: install-assets build-assets collectstatic
	@echo "$(GREEN)✅ Assets rebuilt and collected$(NC)"

# ── Skeleton Manifest ─────────────────────────────────────────────────
# Runs the Django management command to produce a static JSON manifest
# consumed by the Astro frontend (SkeletonBridge.astro).
skeleton-manifest:
	$(MAKE) -C backend skeleton-manifest

# ── Docker targets ────────────────────────────────────────────────────
build: install-assets build-assets
	$(DC) build

up:
	$(DC) up -d

down:
	$(DC) down

logs:
	$(DC) logs -f

restart:
	$(DC) restart

front-logs:
	$(DC) logs -f frontend

back-logs:
	$(DC) logs -f backend

worker-logs:
	$(DC) logs -f worker

status:
	$(DC) ps

# ── Rebuild targets ────────────────────────────────────────────────────
rebuild-backend:
	$(DC) build --no-cache backend worker

rebuild-frontend:
	$(DC) build --no-cache frontend

# ── Redeploy (front + back + attached containers) ──────────────────────
# Single command to pick up the latest changes: runs the same checks the
# dispatcher uses (make check / make frontend-check), rebuilds the images,
# then recreates the whole stack (backend, worker, scheduler, frontend).
# Invoke via the Evidara dispatcher with:
#   cd projects && make website-ctc redeploy
#   cd projects && make redeploy-with-stack WEBSITE=operit-custom-platform  (alias below)
redeploy: check frontend-check
	@echo "$(CYAN)🔄 Redeploying $(PROJECT) — backend + worker + scheduler + frontend...$(NC)"
	$(DC_ALL) build backend worker scheduler frontend
	$(DC_ALL) up -d --force-recreate backend worker scheduler frontend
	@echo "$(GREEN)✅ Redeploy complete — stack status:$(NC)"
	$(DC_ALL) ps

# ── Clean Docker resources ─────────────────────────────────────────────
clean:
	rm -rf assets/bundles node_modules

clean-docker:
	@echo "$(CYAN)🧹 Cleaning Docker resources for $(PROJECT)...$(NC)"
	-$(DC) down -v --remove-orphans 2>/dev/null || true
	@echo "$(GREEN)✅ Clean complete$(NC)"

# Safe clean-unused: generated files + compose down + prune, volumes KEPT.
# (clean-docker above is the destructive variant — it drops volumes.)
clean-unused: clean
	@echo "$(CYAN)🧹 Cleaning unused resources for $(PROJECT) (volumes kept)...$(NC)"
	-$(DC) down --remove-orphans 2>/dev/null || true
	@find . -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null || true
	@docker container prune -f 2>/dev/null || true
	@docker image prune -f 2>/dev/null || true
	@docker builder prune -f 2>/dev/null || true
	@echo "$(GREEN)✅ clean-unused complete — files and unused Docker resources removed (volumes preserved)$(NC)"

# ── Documentation (local + central Docus) ──────────────────────────────
# Local docs targets operate on this project's ./docs/ markdown files
# Global targets delegate to the central docs/ Docus site

docs-check: ## Check local docs for broken links (requires markdown-link-check)
	@if command -v markdown-link-check >/dev/null 2>&1; then \
		find docs -name "*.md" -exec markdown-link-check {} \;; \
	else \
		echo "markdown-link-check not installed; run: npm i -g markdown-link-check"; \
	fi

docs-serve: ## Serve local docs with a simple markdown preview (requires grip)
	@if command -v grip >/dev/null 2>&1; then \
		grip docs/README.md; \
	else \
		echo "grip not installed; run: pip install grip"; \
	fi

docs-clean: ## Clean any generated local docs artifacts
	@rm -rf docs/.build docs/.vitepress 2>/dev/null; echo "cleaned"

# Global Docus documentation targets (delegate to workspace docs/)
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
