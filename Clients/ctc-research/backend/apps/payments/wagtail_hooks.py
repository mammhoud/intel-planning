"""Wagtail admin registration for the payment ledger.

The "Payments" group keeps the same ``menu_order`` the learning app used for its
combined Enrollments & Payments menu, so the admin menu does not reshuffle when
the LMS goes away.
"""

from django.utils.translation import gettext_lazy as _
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSetGroup

from .snippets import (
    PaymentRefundViewSet,
    PaymentTransactionViewSet,
    PaymentWebhookLogViewSet,
)


class PaymentsSnippetViewSetGroup(SnippetViewSetGroup):
    menu_label = _("Payments")
    menu_icon = "wagtailfontawesomesvg/solid/wallet.svg"
    menu_order = 150
    items = (
        PaymentTransactionViewSet,
        PaymentRefundViewSet,
        PaymentWebhookLogViewSet,
    )


register_snippet(PaymentsSnippetViewSetGroup)
