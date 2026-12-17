"""Commerce services for domain.

Handles certificate management.

Payments moved out of this package into ``apps.payments`` — the gateway
implementations, the ledger models and the webhook handling all live there now:

    from apps.payments.gateways import get_gateway
    from apps.payments.models import PaymentTransaction
    from apps.payments.services import start_transaction
"""

from .certificate import CertificateServiceBase

__all__ = [
    "CertificateServiceBase",
]
