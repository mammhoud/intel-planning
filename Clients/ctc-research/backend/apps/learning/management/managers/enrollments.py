"""EnrollmentManager — reconstructed placeholder.

The original manager implementation (custom queryset helpers used by the LMS
enrollment flows) is missing from this checkout. This placeholder preserves
the import surface (``objects = EnrollmentManager()`` on ``Enrollment``) with
a plain manager; custom helpers must be restored from the original source.
"""

from django.db import models


class EnrollmentManager(models.Manager):
    """Minimal stand-in for the original enrollment manager."""

    pass
