"""Abuse controls for unauthenticated public endpoints.

``POST /api/newsletter/subscribe/`` is open to the internet and sends a welcome
email to whatever address is posted, which makes it a target for address
harvesting and mail bombing. Two cheap controls live here:

* :func:`rate_limited` — a fixed-window counter per client IP in the Django
  cache (defaults: 5 signups per 15 minutes).
* :func:`client_ip` — the visitor address to count against.

Client IP behind the proxy
--------------------------
The site is served through Traefik (``traefik-net``) and the Astro container,
so ``REMOTE_ADDR`` is the proxy's address for every visitor. Counting on it
alone would put the whole site in one bucket. Instead:

* a peer that is *not* a trusted proxy is the client — its header is ignored,
  so a direct caller cannot choose its own bucket;
* a peer that *is* trusted (loopback / RFC1918 / ULA by default, see
  ``TRUSTED_PROXY_NETWORKS``) may forward ``X-Forwarded-For``, which is walked
  right to left skipping trusted hops. The right-most untrusted entry is the
  visitor. Traefik appends the real peer to any header the client sent, so
  prepended entries are spoofable and are never used.

Counters use ``django.core.cache``. Without ``CACHES`` in settings that is the
per-process LocMemCache, so the limit is per worker; point ``CACHES`` at the
Redis instance already used for the task broker when several workers serve the
site.
"""

from __future__ import annotations

import functools
import ipaddress
import logging
import time

from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

# Defaults are overridable per deployment without a code change.
NEWSLETTER_SIGNUP_LIMIT = 5
NEWSLETTER_SIGNUP_WINDOW = 15 * 60  # seconds

# Contact mail is heavier than a signup (admin notification + audit row), so
# the public form gets a tighter budget.
CONTACT_SUBMIT_LIMIT = 3
CONTACT_SUBMIT_WINDOW = 15 * 60  # seconds

# Peers allowed to speak for the client. Loopback + the private ranges Docker
# and Traefik use; override with TRUSTED_PROXY_NETWORKS when the proxy lives
# elsewhere.
DEFAULT_TRUSTED_PROXY_NETWORKS = (
    "127.0.0.0/8",
    "10.0.0.0/8",
    "172.16.0.0/12",
    "192.168.0.0/16",
    "::1/128",
    "fc00::/7",
    "fe80::/10",
)


@functools.lru_cache(maxsize=8)
def _parse_networks(entries: tuple[str, ...]) -> tuple[ipaddress._BaseNetwork, ...]:
    networks = []
    for entry in entries:
        try:
            networks.append(ipaddress.ip_network(entry, strict=False))
        except ValueError:
            logger.warning("trusted proxy network %r is not a CIDR — ignored", entry)
    return tuple(networks)


def _networks() -> tuple[ipaddress._BaseNetwork, ...]:
    configured = getattr(settings, "TRUSTED_PROXY_NETWORKS", None)
    entries = tuple(configured) if configured else DEFAULT_TRUSTED_PROXY_NETWORKS
    return _parse_networks(entries)


def _parse_ip(value: str) -> ipaddress._BaseAddress | None:
    """Parse an address, tolerating ``ip:port`` and ``[v6]:port`` forms."""
    value = (value or "").strip()
    if not value:
        return None
    if value.startswith("["):
        end = value.find("]")
        value = value[1:end] if end != -1 else value[1:]
    elif value.count(":") == 1 and "." in value:
        value = value.split(":", 1)[0]
    try:
        return ipaddress.ip_address(value)
    except ValueError:
        return None


def _is_trusted_proxy(address: ipaddress._BaseAddress | None) -> bool:
    if address is None:
        return False
    return any(
        address.version == network.version and address in network
        for network in _networks()
    )


def client_ip(request) -> str:
    """The visitor address used as the throttle key."""
    peer_raw = request.META.get("REMOTE_ADDR", "")
    peer = _parse_ip(peer_raw)
    if not _is_trusted_proxy(peer):
        # Direct caller: whatever it claims in a header is not evidence.
        return str(peer) if peer is not None else (peer_raw or "unknown")

    hops = [
        hop
        for hop in (
            _parse_ip(part)
            for part in request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")
        )
        if hop is not None
    ]
    for hop in reversed(hops):
        if not _is_trusted_proxy(hop):
            return str(hop)
    if hops:
        # Every hop was a proxy (e.g. only proxies on the path): the left-most
        # is the closest thing to the client we have.
        return str(hops[0])

    real_ip = _parse_ip(request.META.get("HTTP_X_REAL_IP", ""))
    if real_ip is not None and not _is_trusted_proxy(real_ip):
        return str(real_ip)

    return str(peer) if peer is not None else "unknown"


def contact_rate_limited(identifier: str) -> bool:
    """Throttle state for ``POST /fragment/contact/``."""
    return rate_limited(
        "contact-submit",
        identifier,
        limit=getattr(settings, "CONTACT_SUBMIT_LIMIT", CONTACT_SUBMIT_LIMIT),
        window=getattr(settings, "CONTACT_SUBMIT_WINDOW", CONTACT_SUBMIT_WINDOW),
    )


def rate_limited(
    scope: str,
    identifier: str,
    *,
    limit: int | None = None,
    window: int | None = None,
) -> bool:
    """True when ``identifier`` has exceeded ``limit`` hits in this window."""
    limit = limit or getattr(settings, "NEWSLETTER_SIGNUP_LIMIT", NEWSLETTER_SIGNUP_LIMIT)
    window = window or getattr(settings, "NEWSLETTER_SIGNUP_WINDOW", NEWSLETTER_SIGNUP_WINDOW)
    bucket = int(time.time() // window)
    key = f"abuse:{scope}:{identifier}:{bucket}"
    try:
        count = cache.incr(key)
    except ValueError:
        # Key absent (first hit in this window) or already expired.
        cache.add(key, 1, window)
        count = 1
    return count > limit
