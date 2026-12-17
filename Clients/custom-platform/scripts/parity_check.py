#!/usr/bin/env python3
"""Cross-road text parity check — Django (:8074) vs Astro (:3000).

Both roads render the same product from the same data, so the *text* of a page
must agree even though the markup is produced twice. This script fetches each
path from both origins, extracts text nodes with ``html.parser`` (never regex
tag stripping), and diffs the two multisets.

Usage (from the project root, both servers running):

    python3 scripts/parity_check.py                     # /courses/ /contact/ /about/
    python3 scripts/parity_check.py --paths / /webinars/
    python3 scripts/parity_check.py --strict            # no known-chrome allowlist
    python3 scripts/parity_check.py --show-known -v     # print chrome diffs too
    python3 scripts/parity_check.py --json              # machine-readable result

Exit codes: 0 = no unexpected drift, 1 = drift or a page failed on either road,
2 = a server is not answering (start ``make backend-dev`` and ``bun run dev``).

``/courses/`` now 301s to ``/webinars/`` on both roads. Redirects are followed,
the chain is reported, and the two roads must land on the same final path — so
the retired URL stays covered instead of being silently skipped.

KNOWN_CHROME lists the differences that are structural rather than content:
cookie-consent wording, the signed-out profile panel, icon markers that Astro
renders as text, and a section heading the Django streamfield emits but the
Astro section primitive does not. They are counted and summarised, never hidden
silently; ``--strict`` turns them into failures.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urlparse

DJANGO = "http://localhost:8074"
ASTRO = "http://localhost:3000"
DEFAULT_PATHS = ("/courses/", "/contact/", "/about/")

# Nodes to ignore while collecting text: code and icons carry no copy.
SKIP_TAGS = {"script", "style", "noscript", "template", "svg", "path"}

# Structural cross-road differences (see module docstring). Matched against the
# normalised node text, case-insensitively, as whole-node patterns.
KNOWN_CHROME = (
    r"this site uses cookies only for essential functionality.*",
    r"django-allauth headless · .*",
    r"security & mfa",
    r"loading…",
    r"email address",
    r"sign in to manage your bookings and registrations",
    r"0",
    r"format|record|register|room|programme|publish|host|brief",  # Astro icon markers
    r"how a session runs|what we run|the programme|categories and judging",  # streamfield headings
    # The shared Django content region emits a body heading (page.body_heading,
    # falling back to the page title) above the streamfield body; the Astro
    # section primitive renders the body HTML only. On /webinars/ that heading
    # is the page title, so it is allowed here — a nav-label *mismatch* still
    # shows up, because the label appears four more times on both roads.
    r"webinars",
)
_KNOWN_RE = tuple(re.compile(rf"^(?:{p})$", re.IGNORECASE) for p in KNOWN_CHROME)


class TextNodes(HTMLParser):
    """Collect whitespace-normalised body text nodes, skipping code and icons.

    ``<head>`` is excluded on purpose: the two roads set document titles and
    meta copy independently, and this check is about rendered page text.
    """

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.nodes: list[str] = []
        self._skipping = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        if tag in SKIP_TAGS or tag == "head":
            self._skipping += 1

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if (tag in SKIP_TAGS or tag == "head") and self._skipping:
            self._skipping -= 1

    def handle_data(self, data):
        if self._skipping:
            return
        text = " ".join(data.replace("\u00a0", " ").split())
        if text:
            self.nodes.append(text)


def text_nodes(html: str) -> list[str]:
    parser = TextNodes()
    parser.feed(html)
    parser.close()
    return parser.nodes


class _Recorder(urllib.request.HTTPRedirectHandler):
    """Record every hop so a retired URL reports the redirect it took."""

    def __init__(self) -> None:
        self.chain: list[tuple[int, str]] = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.chain.append((code, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def path_of(url: str) -> str:
    """Compare routes, not origins: the two roads listen on different ports."""
    parsed = urlparse(url)
    return parsed.path + (f"?{parsed.query}" if parsed.query else "")


def fetch(base: str, path: str, timeout: float) -> dict:
    """GET base+path, following redirects. Returns status, hops, final URL, text nodes."""
    url = urllib.request.urljoin(base, path)
    recorder = _Recorder()
    opener = urllib.request.build_opener(recorder)
    try:
        with opener.open(url, timeout=timeout) as response:
            html = response.read().decode(response.headers.get_content_charset() or "utf-8", "replace")
            final = response.geturl()
            return {
                "status": response.status,
                "final_url": final,
                "final_path": path_of(final),
                "redirected": path_of(final) != path_of(url),
                "chain": recorder.chain,
                "nodes": text_nodes(html),
            }
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        final = exc.geturl() or url
        return {
            "status": exc.code,
            "final_url": final,
            "final_path": path_of(final),
            "redirected": path_of(final) != path_of(url),
            "chain": recorder.chain,
            "nodes": text_nodes(body),
        }


def wait_for(base: str, timeout: float) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(base + "/", timeout=3):
                return True
        except urllib.error.HTTPError:
            return True  # answering, even with an error status
        except OSError:
            time.sleep(0.5)
    return False


def is_symbol(text: str) -> bool:
    """Icon glyphs and arrows are markup, not copy (✓, →, •, ←)."""
    return not any(ch.isalnum() for ch in text) and len(text) <= 4


def is_known(text: str) -> bool:
    return is_symbol(text) or any(rx.match(text) for rx in _KNOWN_RE)


def compare(path: str, a: dict, b: dict) -> dict:
    """Diff two fetches. ``a`` is the Django road, ``b`` the Astro road."""
    ca, cb = Counter(a["nodes"]), Counter(b["nodes"])
    only_a = sorted((ca - cb).elements())
    only_b = sorted((cb - ca).elements())
    known = [t for t in only_a + only_b if is_known(t)]
    unexpected = [t for t in only_a + only_b if not is_known(t)]
    return {
        "path": path,
        "django": {
            "status": a["status"], "final_url": a["final_url"],
            "final_path": a["final_path"], "nodes": len(a["nodes"]),
        },
        "astro": {
            "status": b["status"], "final_url": b["final_url"],
            "final_path": b["final_path"], "nodes": len(b["nodes"]),
        },
        "only_django": only_a,
        "only_astro": only_b,
        "known_chrome": known,
        "unexpected": unexpected,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare Django and Astro page text for drift.")
    parser.add_argument("--a", default=DJANGO, help=f"Django origin (default {DJANGO})")
    parser.add_argument("--b", default=ASTRO, help=f"Astro origin (default {ASTRO})")
    parser.add_argument("--paths", nargs="+", default=list(DEFAULT_PATHS), help="paths to compare")
    parser.add_argument("--timeout", type=float, default=20.0, help="per-request timeout in seconds")
    parser.add_argument("--strict", action="store_true", help="treat known chrome diffs as failures")
    parser.add_argument("--show-known", action="store_true", help="print known chrome diffs")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    parser.add_argument("-v", "--verbose", action="store_true", help="print per-page redirect chains")
    args = parser.parse_args(argv)

    for label, base in (("Django", args.a), ("Astro", args.b)):
        if not wait_for(base, 10):
            print(f"{label} origin is not answering at {base}.", file=sys.stderr)
            print("Start it first: `make backend-dev` (Django) and `cd frontend && bun run dev` (Astro).", file=sys.stderr)
            return 2

    results = []
    for path in args.paths:
        a = fetch(args.a, path, args.timeout)
        b = fetch(args.b, path, args.timeout)
        results.append(compare(path, a, b))
        if args.verbose:
            for label, side in (("django", a), ("astro", b)):
                hops = " ".join(f"{code} {path_of(target)}" for code, target in side["chain"])
                route = f"{hops} -> " if hops else ""
                print(f"  {label:7} {route}{side['status']} {side['final_path']}")

    failed = False
    if not args.json:
        width = max(len(r["path"]) for r in results)
        print(f"\n{'path'.ljust(width)}  {'django':>14}  {'astro':>14}  result")
        for r in results:
            d, s = r["django"], r["astro"]
            problems = []
            if d["status"] != 200 or s["status"] != 200:
                problems.append("non-200")
            if d["final_path"].rstrip("/") != s["final_path"].rstrip("/"):
                problems.append(f"final path differs ({d['final_path']} vs {s['final_path']})")
            if r["unexpected"]:
                problems.append(f"{len(r['unexpected'])} unexpected node(s)")
            if args.strict and r["known_chrome"]:
                problems.append(f"{len(r['known_chrome'])} known chrome node(s)")
            if problems:
                failed = True
            verdict = "OK" if not problems else "DRIFT — " + ", ".join(problems)
            left = f"{d['status']} {d['nodes']}n"
            right = f"{s['status']} {s['nodes']}n"
            print(f"{r['path'].ljust(width)}  {left:>14}  {right:>14}  {verdict}")

        for r in results:
            notes = []
            if r["only_django"] or r["only_astro"]:
                notes.append(r)
            if not notes:
                continue
            print(f"\n{r['path']}  (django {r['django']['final_path']} · astro {r['astro']['final_path']})")
            shown_known = 0
            for text in r["only_django"]:
                if is_known(text) and not (args.strict or args.show_known):
                    shown_known += 1
                    continue
                print(f"  only django: {text[:160]}")
            for text in r["only_astro"]:
                if is_known(text) and not (args.strict or args.show_known):
                    shown_known += 1
                    continue
                print(f"  only astro:  {text[:160]}")
            if shown_known and not (args.strict or args.show_known):
                print(f"  (+{shown_known} known cross-road chrome node(s); --show-known to list)")

        print()
        if failed:
            print("Parity drift detected. Text nodes differ — inspect the roads above.")
        else:
            print("Parity OK: no unexpected text drift on the compared paths.")
    if args.json:
        print(json.dumps({"results": results, "failed": failed}, ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
