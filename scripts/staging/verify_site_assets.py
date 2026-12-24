#!/usr/bin/env python3
"""Verify a site's frontend asset pipeline for any brand/project path.

Brand identity and project path are explicit arguments so the same command
works for every client/domain project without editing this script.

Usage:
    python scripts/staging/verify_site_assets.py \
        --brand acme --project-path platforms/acme --domain acme.com
    python scripts/staging/verify_site_assets.py \
        --brand acme --project-path platforms/acme --strict

Exit codes:
    0 = all checks passed
    1 = one or more checks failed
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Iterable


class Colors:
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    RESET = "\033[0m"


def log_ok(msg: str) -> None:
    print(f"{Colors.GREEN}✅ {msg}{Colors.RESET}")


def log_warn(msg: str) -> None:
    print(f"{Colors.YELLOW}⚠️  {msg}{Colors.RESET}")


def log_err(msg: str) -> None:
    print(f"{Colors.RED}❌ {msg}{Colors.RESET}")


def log_info(msg: str) -> None:
    print(f"{Colors.CYAN}ℹ️  {msg}{Colors.RESET}")


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def find_files(pattern: str, root: Path) -> Iterable[Path]:
    return root.rglob(pattern)


class CheckResult:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def add_error(self, msg: str) -> None:
        self.errors.append(msg)

    def add_warning(self, msg: str) -> None:
        self.warnings.append(msg)

    @property
    def ok(self) -> bool:
        return not self.errors


class SiteContext:
    def __init__(
        self,
        *,
        brand: str,
        project_root: Path,
        workspace_root: Path,
        identity: str,
        domain: str | None,
        proxy_root: Path,
        shared_assets: Path,
        webpack_config: Path | None,
    ) -> None:
        self.brand = brand
        self.project_root = project_root
        self.workspace_root = workspace_root
        self.identity = identity
        self.domain = domain
        self.proxy_root = proxy_root
        self.shared_assets = shared_assets
        self.webpack_config = webpack_config

    def project_rel(self) -> str:
        try:
            return str(self.project_root.resolve().relative_to(self.workspace_root.resolve()))
        except ValueError:
            return str(self.project_root)


def check_templates(ctx: SiteContext) -> CheckResult:
    result = CheckResult()
    allowed_bundles = {"static", "main", "app", "theme"}
    candidates = [
        ctx.project_root / "assets" / "templates",
        ctx.project_root / "backend" / "assets" / "templates",
        ctx.project_root / "templates",
    ]
    templates_dir = next((p for p in candidates if p.exists()), candidates[0])
    if not templates_dir.exists():
        result.add_warning(f"No templates dir found at {templates_dir}")
        return result

    for path in find_files("*.html", templates_dir):
        text = read_text(path)
        for match in re.finditer(r"{%\s*render_bundle\s+['\"]([^'\"]+)['\"]", text):
            bundle = match.group(1)
            if bundle not in allowed_bundles:
                result.add_error(
                    f"{path}: unknown render_bundle chunk '{bundle}'. Allowed: {allowed_bundles}"
                )
    return result


def check_django_settings(ctx: SiteContext) -> CheckResult:
    result = CheckResult()
    root = ctx.project_root
    candidates = [
        root / "backend" / "configs" / "base" / "assets.py",
        root / "configs" / "base" / "assets.py",
        root / "backend" / "settings" / "assets.py",
        root / "settings" / "assets.py",
        root.parent / "configs" / "base" / "assets.py",
    ]
    assets_py = next((c for c in candidates if c.exists()), None)
    if assets_py is None:
        result.add_error(f"No Django asset settings module found for {root}")
        return result
    text = read_text(assets_py)

    expected_patterns = [
        (r'MEDIA_URL\s*=\s*settings\.get\("MEDIA_URL",\s*"/media/"\)', "MEDIA_URL default"),
        (r'STATIC_URL\s*=\s*settings\.get\("STATIC_URL",\s*"/static/"\)', "STATIC_URL default"),
        (r'STATIC_ROOT\s*=\s*str\(settings\.get\("STATIC_ROOT",\s*ASSETS_DIR\s*\/\s*"staticfiles"\)\)', "STATIC_ROOT default"),
        (r'MEDIA_ROOT\s*=\s*str\(settings\.get\("MEDIA_ROOT",\s*str\(MEDIA_DIR\)\)\)', "MEDIA_ROOT default"),
    ]
    for pattern, label in expected_patterns:
        if not re.search(pattern, text):
            result.add_error(f"{assets_py}: missing or unexpected {label}")
    return result


def _find_webpack_config(ctx: SiteContext) -> Path | None:
    if ctx.webpack_config:
        return ctx.webpack_config
    candidates = [
        ctx.project_root / "webpack" / "site.config.js",
        ctx.project_root / "webpack.config.js",
        ctx.project_root / "assets" / "webpack.config.js",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def check_webpack_config(ctx: SiteContext) -> CheckResult:
    result = CheckResult()
    webpack_main = _find_webpack_config(ctx)
    if webpack_main is None:
        result.add_warning(f"No webpack config found under {ctx.project_root}")
        return result
    text = read_text(webpack_main)
    identity = ctx.identity

    if identity not in text and ctx.brand not in text:
        result.add_error(
            f"{webpack_main}: brand/identity '{identity}' not referenced in webpack config"
        )

    if f"/static/bundles/{identity}/" not in text and "static/bundles/${" not in text:
        result.add_error(
            f"{webpack_main}: publicPath must reference /static/bundles/{identity}/"
        )
    else:
        log_ok(f"webpack publicPath references /static/bundles/{identity}/")

    if "assets" not in text or "bundles" not in text:
        result.add_error(f"{webpack_main}: output path must resolve under assets/bundles")
    return result


def check_nginx_config(ctx: SiteContext) -> CheckResult:
    result = CheckResult()
    nginx_conf = ctx.proxy_root / "nginx" / "assets.conf.template"
    text = read_text(nginx_conf)
    identity = ctx.identity
    if not text:
        result.add_warning(f"Nginx assets template not found at {nginx_conf}")
        return result

    for loc in (f"location /{identity}/static/", f"location /{identity}/media/"):
        if loc not in text:
            result.add_error(f"{nginx_conf}: missing {loc}")

    compose_text = read_text(ctx.proxy_root / "docker-compose.assets.yml")
    if not compose_text:
        result.add_warning("docker-compose.assets.yml not found; skipping mount checks")
        return result

    rel = ctx.project_rel()
    required_mounts = [
        f"../../{rel}/assets/staticfiles:/var/www/sites/{identity}/static:ro",
        f"../../assets/media/{identity}:/var/www/media/{identity}:ro",
    ]
    for mount in required_mounts:
        if mount not in compose_text:
            result.add_error(
                f"{ctx.proxy_root / 'docker-compose.assets.yml'}: missing volume mount '{mount}'"
            )
    return result


def check_traefik_routing(ctx: SiteContext) -> CheckResult:
    result = CheckResult()
    traefik_file = ctx.proxy_root / "configs" / "traefik" / "dynamic" / f"{ctx.identity}.yml"
    text = read_text(traefik_file)
    if not text:
        result.add_warning(f"Traefik dynamic config not found at {traefik_file}")
        return result

    if "assets-proxy:80" not in text:
        result.add_error(f"{traefik_file}: static/media service does not route to assets-proxy:80")
    if "PathPrefix(`/static/`)" not in text or "PathPrefix(`/media/`)" not in text:
        result.add_error(f"{traefik_file}: missing /static/ or /media/ PathPrefix rules")

    if ctx.domain:
        media_servers = ctx.proxy_root / "configs" / "traefik" / "dynamic" / "media-servers.yml"
        media_text = read_text(media_servers)
        if media_text and f"Host(`media.{ctx.domain}`)" not in media_text:
            result.add_error(f"{media_servers}: missing media.{ctx.domain} router")
    return result


def check_bundles_json(ctx: SiteContext, strict: bool) -> CheckResult:
    result = CheckResult()
    candidates = [
        ctx.project_root / "assets" / "bundles" / ctx.identity / "bundles.json",
        ctx.shared_assets / "bundles" / ctx.identity / "bundles.json",
    ]
    bundles_json = next((p for p in candidates if p.exists()), candidates[0])
    if not bundles_json.exists():
        msg = (
            f"{bundles_json} not found. Build assets with: "
            f"make build-assets WEBSITE={ctx.brand} PROJECT_PATH={ctx.project_rel()}"
        )
        if strict:
            result.add_error(msg)
        else:
            result.add_warning(msg)
        return result

    try:
        data = json.loads(bundles_json.read_text(encoding="utf-8"))
        status = data.get("status", "unknown")
        if status != "done":
            result.add_error(f"{bundles_json}: webpack status is '{status}', expected 'done'")
        else:
            log_ok(f"bundles.json is valid (status={status})")
    except json.JSONDecodeError as exc:
        result.add_error(f"{bundles_json}: invalid JSON ({exc})")
    return result


def parse_args() -> argparse.Namespace:
    workspace_default = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(
        description="Verify a site asset pipeline using explicit brand/project-path arguments."
    )
    parser.add_argument("--brand", required=True, help="Brand identity (e.g. acme)")
    parser.add_argument("--project-path", required=True, help="Project directory path")
    parser.add_argument(
        "--identity",
        help="Public identity for bundle/media namespaces (default: --brand)",
    )
    parser.add_argument("--domain", help="Public domain for Traefik media router checks")
    parser.add_argument(
        "--workspace-root",
        default=str(workspace_default),
        help="Workspace root used to resolve relative project/proxy paths",
    )
    parser.add_argument(
        "--proxy-root",
        help="Proxy directory (default: <workspace-root>/platforms/proxy)",
    )
    parser.add_argument(
        "--shared-assets",
        help="Shared assets root (default: <workspace-root>/assets)",
    )
    parser.add_argument("--webpack-config", help="Explicit webpack config path")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail if webpack bundles.json is missing (default: warn only)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    workspace_root = Path(args.workspace_root).resolve()
    project_path = Path(args.project_path)
    project_root = (
        project_path if project_path.is_absolute() else (workspace_root / project_path)
    ).resolve()
    if not project_root.exists():
        log_err(f"Cannot verify {args.brand!r}: project path not found: {project_root}")
        return 1

    ctx = SiteContext(
        brand=args.brand.strip().lower(),
        project_root=project_root,
        workspace_root=workspace_root,
        identity=(args.identity or args.brand).strip().lower(),
        domain=args.domain,
        proxy_root=Path(args.proxy_root).resolve()
        if args.proxy_root
        else workspace_root / "platforms" / "proxy",
        shared_assets=Path(args.shared_assets).resolve()
        if args.shared_assets
        else workspace_root / "assets",
        webpack_config=Path(args.webpack_config).resolve() if args.webpack_config else None,
    )

    log_info(
        f"Verifying asset pipeline for brand '{ctx.brand}' "
        f"(identity '{ctx.identity}', path: {ctx.project_root})"
    )

    checks = [
        ("Templates", check_templates(ctx)),
        ("Django Settings", check_django_settings(ctx)),
        ("Webpack Config", check_webpack_config(ctx)),
        ("Nginx Config", check_nginx_config(ctx)),
        ("Traefik Routing", check_traefik_routing(ctx)),
        ("Webpack bundles.json", check_bundles_json(ctx, args.strict)),
    ]

    all_ok = True
    for label, result in checks:
        print(f"\n{Colors.CYAN}── {label} ──{Colors.RESET}")
        if result.ok and not result.warnings:
            log_ok("passed")
        else:
            for warning in result.warnings:
                log_warn(warning)
            for error in result.errors:
                log_err(error)
        if not result.ok:
            all_ok = False

    print()
    if all_ok:
        log_ok(f"All asset pipeline checks passed for {ctx.brand}.")
        return 0
    log_err(f"Asset pipeline verification failed for {ctx.brand}.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
