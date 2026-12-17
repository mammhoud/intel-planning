# Custom Platforms Landing

The public custom-platform site: a single catalog document that presents every
product the monorepo ships, plus the projects behind them, all managed as
Wagtail content and rendered as finished server-side HTML.

## Catalog

**Catalog**:
The single merged document (the Products page) that lists every product and every project in one place.
_Avoid_: product listing, products page, the line

**Product**:
A commercial offering with its own reference page: editions & pricing, tech stack, and reference snippets.
_Avoid_: offering, solution, line item

**Project**:
A repository artifact in the monorepo inventory, described by what it is and what it shares. Distinct from Product: products are sold in editions, projects exist in the repo.
_Avoid_: repo entry, module

**Category**:
How a product is positioned in the catalog: application, platform, or library.
_Avoid_: type, kind

**Flagship**:
The product given featured treatment at the top of the catalog (Operit POS). Determined by product identity, not by tree order.

**Edition**:
A priced tier of a product, each with its own name, price, and feature set.
_Avoid_: tier, plan, version

## Reuse

**Reference snippet**:
Reusable code or model material published on a product page so other products and projects can copy the pattern.
_Avoid_: code sample, example

**Shared feature / Own feature**:
On a project, whether a capability is reused across the monorepo (shared) or standalone to that project (own).
_Avoid_: common, unique

## Delivery

**Render mode**:
How a page is delivered — either as finished HTML from the server (fusion-render) or as data for the frontend to render (data-api). One content source serves both.
_Avoid_: server-side vs client-side, mode

**AHA stack**:
The server-first architecture every site ships on: Astro renders the document, HTMX swaps fragments, Alpine hydrates micro-interactions.
_Avoid_: the stack, AHA

## Membership

**Subscription**:
A member's seat in a course — the enrollment row that carries its status (`active`, `paused`, `completed`) and the pause/resume control. Paused is a first-class state, not a soft delete: a paused subscription must stay listed or the member loses the only control that resumes it.
_Avoid_: membership, license, seat

**Enrollment control**:
The authenticated mutation that changes a subscription's status — `POST /profile/settings/learning/enrollment/<pk>/<status>/`, answered as an HTMX fragment swapped into `#profile-panel`. Unknown statuses and other accounts' enrollments 404.
_Avoid_: unsubscribe, toggle

**Profile card**:
The one member card, served at `/people/<username>/` as a full document or as an HTMX card-only fragment, built by `apps/domain/services/profiles/cards.py` and rendered by `pages/partials/profile_card.html`.
_Avoid_: avatar card, bio box

**Visibility (three separate questions)**:
Who may *read* the detail (`can_view_detail`), the *rendered* state — `public` when the full card shows, `private` when it is collapsed (`resolve_visibility`) — and what a shared cache may *store* (`cache_control_for`). They are deliberately not one flag: a members-only profile viewed by a signed-in member is `public` to the render rule but `private, max-age=60` to the cache rule, while the anonymised shell an anonymous visitor gets is shared-cacheable (`public, max-age=300`) because cacheability follows what the response *contains*, not the owner's stored setting.
_Avoid_: privacy setting, visibility flag

**Role**:
A Django group. There is no separate role model in this product — `Moderators`, `Editors` and `Moderator Group` carry the permissions and the moderation queue reads the group.
_Avoid_: user role, ca_user_role, role record
