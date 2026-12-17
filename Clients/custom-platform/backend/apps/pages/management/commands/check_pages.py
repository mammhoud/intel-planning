"""Check every page linked from the site header.

Runs the same Wagtail-managed navigation contract the header consumes
(``core.site.get_nav_items``), walks every top-level item and dropdown child,
and requests each internal URL through Django's test client. A header link
that redirects, 404s or errors is a stale navigation entry — this command
fails with the list so a release cannot ship a dead header.

Usage:
    python manage.py check_pages
"""

from django.core.management.base import BaseCommand, CommandError
from django.test import Client

from core.site import get_nav_items


class Command(BaseCommand):
    help = "Verify every header navigation page returns HTTP 200."

    def handle(self, *args, **options):
        nav_items = get_nav_items()
        hrefs: list[str] = []

        def collect(items):
            for item in items:
                href = item.get("href") or ""
                if href.startswith("/") and href not in hrefs:
                    hrefs.append(href)
                collect(item.get("children") or [])

        collect(nav_items)
        if not hrefs:
            raise CommandError("No header navigation links found — is the site seeded?")

        # Use an allowed local host: the command runs outside the test runner,
        # where Django's default "testserver" host would be rejected as 400.
        client = Client(SERVER_NAME="localhost")
        failures: list[tuple[str, object]] = []
        for href in hrefs:
            try:
                response = client.get(href)
                status = response.status_code
            except Exception as exc:  # noqa: BLE001 - report, don't abort the sweep
                status = f"{type(exc).__name__}: {exc}"
            if status != 200:
                failures.append((href, status))

        if failures:
            lines = ["Header page check failed:"]
            lines += [f"  {status}  {href}" for href, status in failures]
            raise CommandError("\n".join(lines))

        self.stdout.write(
            self.style.SUCCESS(f"✅ Header pages OK ({len(hrefs)} URLs, all 200).")
        )
