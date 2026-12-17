# Subscriptions, seats and payments — plan

Status: **active** · Owner: billing/platform · Scope: `Clients/platform/backend/apps/subscriptions`, `/subscribe/`, `/pos/`, `/crm/`, `/pricing/`, `/profile/`

This is the plan of record for the POS/CRM subscription area. It records what
exists, the seat/user/branch model, the phased roadmap (the Tier 1–4 backlog),
and the suggestions raised during the review. It does not restate marketing
copy.

## 1. What exists today

| Area | Implementation |
| --- | --- |
| Catalog | `SubscriptionPlan` (POS / CRM / bundle, monthly or yearly, tiers) seeded by migrations `0002` + `0005` |
| Trial | `is_trial` + `trial_days`; `SubscriptionService.start_trial` activates without payment or invoice |
| CMS options | Wagtail snippet **Snippets → POS & CRM plans**: version, trial, show-payment checkbox, document chooser for the downloadable file |
| Checkout | `CartItem` + `POST /apis/billing/cart/checkout/`; invoice provider issues an **OPEN** invoice, card provider opens Stripe Checkout |
| Payments | `SubscriptionPayment` (invoice/stripe, pending→succeeded), Stripe Checkout over stdlib HTTP, HMAC-signed webhook |
| Entitlements | Token per subscription, hashed API keys with plan quotas, `expires_at` timer |
| Admin | Unfold admin (plans, subscriptions + token/timer, payments, cart, invoices with mark-paid/void actions) + KPI strip |
| Frontend | `/subscribe/`, `/subscribe/<product>/`, `/pos/`, `/crm/`, `/pricing/` (plans + hourly ERP rates), `/profile/` details, cart + "Payment options" modal |

## 2. Seats → users and branches

The commercial unit was a single "seat" number; shops buy **users** and
**branches** together. The model now carries both:

- `SubscriptionPlan.max_seats` — named **users** (0 = unlimited)
- `SubscriptionPlan.max_branches` — locations/branches (0 = unlimited)
- `Subscription.max_seats` / `seats_used` → users purchased / active
- `Subscription.branches` / `branches_used` → branches purchased / active
- `CartItem.seats` and `CartItem.branches` — the cart line records both

Defaults shipped: Starter 1 branch, Growth 5, Scale unlimited, bundle 10,
trial 1. Plans are edited in Wagtail; the admin fieldset is "Users & branches".

Open decision: whether branch count multiplies price (per-branch pricing) or is
only an entitlement limit. Current behaviour is the latter — price stays the
plan price and branches are capped.

## 3. Roadmap (value order)

### Tier 1 — without these the product is exposed

1. **Enforce entitlements on the API.** ✅ Done — `sk_…` keys are validated at
   request time and `/apis/v1/` is gated on subscription status, period and the
   users/branches/key quotas by `ApiV1AuthenticationMiddleware`. See
   [`CRM/docs/adr/0007-public-crm-api-scoped-keys-and-tier-gating.md`](../../../../CRM/docs/adr/0007-public-crm-api-scoped-keys-and-tier-gating.md) for headers,
   the denial matrix, scopes and rotation.
2. **Webhook idempotency, ordering and reconciliation.** Record Stripe
   `event.id`; handle `checkout.session.expired`, `payment_intent.payment_failed`,
   `charge.refunded`; reconcile nightly against the Stripe API.
3. **Dunning + automatic expiry sweep.** `is_expired` is lazy; nothing flips
   `active → expired` or retries a failed card. Add a scheduled task, a
   `past_due` grace period, and a downgrade to the trial/free state.

### Tier 2 — money correctness and support load

4. **Operator runbooks.** Marking an OPEN invoice paid, matching a bank
   transfer, extending a period, reversing a payment, handling a signature
   failure.
5. **Refunds and credits.** No refund path in models, admin or webhook.
6. **Plan changes with proration.** Upgrades reset the full period; seats and
   branches are capped but `*_used` never increments.
7. **Renewal and trial-ending reminders.** 7/3/1-day emails; trial day-10 nudge.

### Tier 3 — compliance and trust

8. **Tax, currency and compliant invoices.** VAT, billing address, sequential
   numbering (the current number uses a random suffix), PDF.
9. **Receipts and lifecycle email.** None sent today.
10. **Trial abuse controls and conversion CTA.**
11. **Audit trail for plan and payment edits** (who changed a price, who marked
    an invoice paid).

### Tier 4 — insurance

12. Request-level idempotency for checkout (double submit).
13. Metrics: checkout conversion, pending-payment age, signature failures.
14. Startup/health guardrail for a missing `STRIPE_SECRET_KEY`.
15. Decide multi-subscription behaviour (POS and CRM can coexist; the profile
    currently shows the newest).

## 4. Design notes / suggestions

- Keep the API as the single source of truth; pages must not hard-code prices
  (the home, `/pricing/`, `/pos/`, `/crm/` and cart all read `/apis/billing/plans/`).
- The show-payment checkbox is a content decision, not a code branch: trial and
  free plans short-circuit checkout in `PaymentService`, so adding a new free
  plan needs no deploy.
- Attach downloads through the Wagtail document chooser; the API exposes
  `download_url` and the card/modal render it only when present.
- Extract the remaining page-level blocks (plan card, cart row, payment modal,
  stat card) into `frontend/src/components/blocks/` once a second consumer
  needs them; today `SubscriptionPlans.astro` is the single component and the
  profile/admin tables are the only duplicated markup.
- Fixtures under `frontend/contracts/profile/` must track the real payload
  (they are contract tests, not sample content).

## See also

- [`CRM/docs/adr/0007-public-crm-api-scoped-keys-and-tier-gating.md`](../../../../CRM/docs/adr/0007-public-crm-api-scoped-keys-and-tier-gating.md) — header formats, denial matrix, scopes, rotation, operator checklist.

## 5. Verification gates

- `manage.py test apps.subscriptions` (cart, invoice OPEN, admin mark-paid,
  card webhook paid, trial without payment, plan CMS flags).
- `astro check` and `astro build` including `/subscribe/*`, `/pos/`, `/crm/`.
- Manual: sign in, add a trial plan, activate; add a paid plan, invoice
  checkout, confirm the OPEN invoice in admin, mark it paid.
