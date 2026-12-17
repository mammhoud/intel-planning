"""Payments — provider-agnostic gateway, ledger and webhook handling.

Canonical home for everything payment-related:

- ``apps.payments.models``    — the transaction ledger (transactions, refunds,
  webhook logs). Target-agnostic: a transaction points at whatever is being
  paid for through a generic foreign key, so the app carries no dependency on
  the purchasable side (event registrations arrive in a later phase).
- ``apps.payments.gateways``  — the gateway contract plus the Stripe and PayPal
  implementations, resolved by name.
- ``apps.payments.services``  — ledger writes and webhook processing, with
  signals for the owning feature to react to.
- ``apps.payments.views``     — signed, idempotent provider webhook endpoints.
"""
