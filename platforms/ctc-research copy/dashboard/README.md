# Evidara CTC — standalone dashboard

A small, self-contained Astro admin app for the **merged** product (courses + events).
It has its own shell, navigation, sign-in screen and loading skeletons, and talks
only to the Django API — it does not share the public site's components.

## Run

```bash
cd Clients/ctc-research/dashboard
npm install
npm run dev          # http://127.0.0.1:3003
```

The dev server proxies `/api`, `/apis`, `/admin`, `/media` and `/static` to
`DASHBOARD_BACKEND_URL` (default `http://127.0.0.1:5070`). Same-origin proxying
is what keeps the Django session cookie and `csrftoken` usable — a direct
cross-port fetch would drop both. In production the reverse proxy mounts the
dashboard and the API on one origin, so the relative URLs are unchanged.

## Sections

| Route | Purpose | API |
|---|---|---|
| `/` | KPIs + next events | `/apis/events/organizer/`, `/api/courses/` |
| `/events` | Lifecycle table, create draft, edit draft/pending events, delete a draft, ticket tiers, submit/approve/reject/publish/cancel/duplicate | `/apis/events/organizer/…` |
| `/registrations` | Per-event attendee list, check-in, refund/cancel one registration, CSV export | `/apis/events/organizer/<slug>/registrations/…` |
| `/analytics` | Funnel totals, conversion, daily activity | `/apis/events/organizer/<slug>/analytics/` |
| `/courses` | Course catalogue search + links to public pages | `/api/courses/` |
| `/login` | allauth headless sign-in | `/api/auth/browser/v1/auth/login` |

## Event editing and tickets

`Edit` opens the event form prefilled from the organizer detail endpoint
(`GET /apis/events/organizer/<slug>/`, which adds description, capacity,
timezone and the join URL to the index row). Only draft and pending-review
events are editable, matching the API's `PATCH` rule.

`Tickets` lists the event's tiers and adds, edits or deletes them through
`/tickets/` and `/tickets/<id>/`. The dialog honours the server's `can_edit`
flag: organizers lose ticket access once an event is published, staff keep it.

## Refunds

Each registration row with a live status offers `Refund`, which posts a reason
to `/apis/events/organizer/<slug>/registrations/<id>/refund/`. The endpoint
reuses the participant refund policy: a collected payment is refunded through
its original provider, an unpaid registration is cancelled, and the refund
window closes when the event starts. Failures (closed window, provider error)
are shown in the dialog and the row stays unchanged.

## Authorisation

The client redirects anonymous visitors to `/login`, but that is only a UX
guard. Every endpoint re-checks ownership on the server: organizers can act on
their own events, staff on any event. Mutations send `X-CSRFToken` from the
`csrftoken` cookie.

## Loading states

`src/components/Skeleton.astro` provides `kpis`, `table`, `chart` and `cards`
placeholders that match each page's final layout, so nothing jumps when data
arrives. Content enters with a short transform/opacity animation that is
disabled under `prefers-reduced-motion`.

## Build

```bash
npm run build     # static output in dist/
```
