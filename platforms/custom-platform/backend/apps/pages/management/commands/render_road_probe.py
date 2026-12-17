"""Probe the three render roads without deploying any containers.

The accepted delivery contract (``docs/plans/render-flow.md``) promises that
every page surface is reachable three ways:

* **Full HTML** — the server-rendered document (public catalog / SEO road).
* **HTMX fragment** — a partial response for an ``HX-Request``, never a
  client-only mock and never a full document.
* **Astro JSON** — an explicit data API contract for client consumers.

This command requests one representative path per road through Django's test
client (no server, no Docker, SQLite-friendly) and exits non-zero on drift, so
CI can gate render-road regressions cheaply::

    python manage.py render_road_probe
    python manage.py render_road_probe --json
"""

from __future__ import annotations

import json

from django.core.management.base import BaseCommand
from django.test import Client

# (name, description) → probe callables below.
FULL_HTML_PATH = "/"
FRAGMENT_PATH = "/fragment/pages/home/"
JSON_PATH = "/apis/navigation/"

# Django's test client defaults to ``testserver``, which the site's
# ALLOWED_HOSTS rejects. ``localhost`` is always allowed by the fallback list.
PROBE_HOST = "localhost"


class Command(BaseCommand):
    help = "Probe the full-HTML, HTMX-fragment and JSON render roads (no containers)."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--json",
            action="store_true",
            help="Emit a machine-readable result payload.",
        )

    def handle(self, *args, **options) -> None:
        client = Client()
        results: list[dict] = []

        results.append(self._probe_full_html(client))
        results.append(self._probe_fragment(client))
        results.append(self._probe_json(client))

        if options["json"]:
            self.stdout.write(json.dumps({"roads": results}, indent=2))

        failures = [r for r in results if not r["ok"]]
        for result in results:
            marker = "✓" if result["ok"] else "✗"
            self.stdout.write(f"{marker} {result['road']}: {result['detail']}")
        if failures:
            raise SystemExit(1)
        self.stdout.write(self.style.SUCCESS("Render-road probe passed."))

    # ── each road ───────────────────────────────────────────────────────────

    def _probe_full_html(self, client) -> dict:
        response = client.get(FULL_HTML_PATH, HTTP_HOST=PROBE_HOST)
        body = response.content.decode("utf-8", "replace")
        ctype = response.headers.get("Content-Type", "")
        ok = (
            response.status_code == 200
            and "text/html" in ctype
            and "<html" in body.lower()
            and "<nav" in body.lower()
        )
        return {
            "road": "full-html",
            "path": FULL_HTML_PATH,
            "status": response.status_code,
            "ok": ok,
            "detail": (
                f"{response.status_code} {ctype.split(';')[0]} — document with nav"
                if ok
                else f"expected a full HTML document, got {response.status_code} {ctype}"
            ),
        }

    def _probe_fragment(self, client) -> dict:
        response = client.get(FRAGMENT_PATH, HTTP_HX_REQUEST="true", HTTP_HOST=PROBE_HOST)
        body = response.content.decode("utf-8", "replace")
        html = body.lower()
        ok = (
            response.status_code == 200
            and "<html" not in html
            and "<body" not in html
            and len(body.strip()) > 0
        )
        return {
            "road": "htmx-fragment",
            "path": FRAGMENT_PATH,
            "status": response.status_code,
            "ok": ok,
            "detail": (
                f"{response.status_code} — {len(body)}-byte partial, no document shell"
                if ok
                else f"expected a partial fragment, got {response.status_code} ({len(body)} bytes)"
            ),
        }

    def _probe_json(self, client) -> dict:
        response = client.get(JSON_PATH, HTTP_HOST=PROBE_HOST)
        ctype = response.headers.get("Content-Type", "")
        ok = response.status_code == 200 and "application/json" in ctype
        detail = f"{response.status_code} {ctype.split(';')[0]}"
        if ok:
            try:
                payload = response.json()
                ok = isinstance(payload, dict) and bool(payload)
                detail += f" — keys: {', '.join(sorted(payload)[:5])}"
            except Exception:
                ok = False
                detail += " — body is not valid JSON"
        return {
            "road": "astro-json",
            "path": JSON_PATH,
            "status": response.status_code,
            "ok": ok,
            "detail": detail,
        }
