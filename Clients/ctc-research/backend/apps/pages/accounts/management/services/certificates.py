"""CertificateService — reconstructed from ``learning/site/certifications.py``.

The original service module is missing (``management/services/`` was an empty
package); the two methods below match the call sites in the certifications
dashboard and issuance views.
"""

from __future__ import annotations

import logging
import uuid

from django.contrib.contenttypes.models import ContentType
from django.utils import timezone

logger = logging.getLogger(__name__)


class CertificateService:
    """Issues and aggregates certificates for a user/profile."""

    @staticmethod
    def get_certificate_profile(user):
        """Certificate dashboard data for ``user``."""
        from apps.handlers.models.profiles.certificate import Certificate

        certificates = Certificate.objects.get_valid_certificates(user)
        return {
            "certificates": certificates,
            "count": certificates.count(),
        }

    @staticmethod
    def issue_certificate(*, content_object, name: str = "", issuer: str = "",
                          issue_date=None, expiry_date=None, description: str = ""):
        """Issue a certificate for ``content_object``.

        Returns ``(success, message, certificate)`` as expected by the view.
        """
        from apps.handlers.models.profiles.certificate import Certificate

        if content_object is None:
            return False, "Missing certificate target.", None

        ct = ContentType.objects.get_for_model(content_object)
        certificate = Certificate(
            name=name or f"Certificate for {content_object}",
            issuer=issuer,
            description=description,
            issue_date=issue_date or timezone.localdate(),
            expiry_date=expiry_date or None,
            status="valid",
            content_type=ct,
            object_id=getattr(content_object, "pk", uuid.uuid4()),
            certificate_id=uuid.uuid4().hex[:16].upper(),
        )
        certificate.save()
        logger.info("issued certificate %s for %s", certificate.certificate_id, content_object)
        return True, "Certificate issued.", certificate
