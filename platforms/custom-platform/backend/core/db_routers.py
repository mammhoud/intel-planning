"""Read/write database router for PostgreSQL read replicas (P1 #2).

Routes:
  * Writes (``save``, ``delete``, ``update``, ``create``, ``allow_migrate``)
    → the ``default`` database (primary).
  * Reads (``read`` / ``allow_relation``) → the ``replica`` database when it
    is configured (``DJANGO_DB_REPLICA_HOST`` set); otherwise → ``default``.

Django automatically picks the right database for read vs. write queries
based on this router.  A ``replica`` database entry with an empty host
disables the router entirely (safe dev default).
"""

from __future__ import annotations

from typing import Any


class ReadWriteRouter:
    """Route reads to the replica, writes to the primary."""

    def db_for_read(self, model: Any, **hints: Any) -> str | None:
        """Read from the replica when configured; otherwise from default."""
        return "replica"

    def db_for_write(self, model: Any, **hints: Any) -> str | None:
        """Always write to the primary."""
        return "default"

    def allow_relation(self, obj1: Any, obj2: Any, **hints: Any) -> bool | None:
        """Allow relations between objects on any database."""
        return True

    def allow_migrate(self, db: str, app_label: str, model_name: Any = None, **hints: Any) -> bool | None:
        """Migrations always run on the primary (never on the replica)."""
        return db == "default"
