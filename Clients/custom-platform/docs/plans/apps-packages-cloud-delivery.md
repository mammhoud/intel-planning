# Operit — packages, apps, cloud linking and downloads

> **Status:** New plan of record (2026-11-23). Nothing in this document is built yet.
> **Owner:** Operit product (platform site + POS/CRM/KIOSK apps)
> **Scope:** the bridge between what `/pricing/` sells (platform plan §8) and what the
> customer installs on a machine (POS `main/`, new KIOSK app, CRM web app).
> **Companions:** [`platform-components-profile-admin.md`](platform-components-profile-admin.md) §7–§8
> (plans, entitlements, purchase journey), [`testing-admin-and-e2e.md`](testing-admin-and-e2e.md)
> §3.8 (delivery tests), `POS/main/docs/licensing.md` (the existing local
> licence implementation this plan supersedes for cloud-connected installs).
> **Tags:** `#operit` `#packages` `#apps` `#licensing` `#downloads` `#kiosk` `#tauri`

---

## 1. What is broken today

Three systems each know a piece of the customer, and none of them talks to the others.

| Layer | What exists (measured 2026-11-23) | What is missing |
|---|---|---|
| Sale | `/pricing/` sells `pos` 49 / `crm` 39 / `pos_crm` 79 / `kiosk` 29 EUR; entitlements are planned server-side only (platform plan §8.1, §8.4) | Nothing on the site leads from "I bought POS" to "here is my installer" |
| App | `POS/main` is a Tauri 2 + React 19 desktop app with embedded SurrealKV, offline-first, `bundle.targets: ["nsis"]` on Windows, `createUpdaterArtifacts: false`, no signing/notarisation, no updater | No cloud identity, no tenant, no plan, no device record; the app cannot tell which package the customer paid for |
| Licence (desktop) | `POS/main/docs/licensing.md`: HMAC-SHA256 `OPOS1.<payload>.<sig>` tokens generated **on the same installation**, `enforce: false` by default, `license_tokens` / `license_payments` tables, activation before sign-in | Tokens are machine-local and unverifiable by the cloud ("This token was not generated on this installation"); no revocation from the server, no plan change propagation, no seat/device counting |
| Cloud | `POS/cloud-server` (Django + Channels) has Organization → Branch, device tokens, WebSocket sync | It does not issue licences, list releases, or serve artifacts |
| CRM | `CRM` is a Django + Astro **web app** (no desktop shell); its own Stripe billing exists in `apps/billing` | No shared package vocabulary with POS; no installer path at all |
| KIOSK | Does not exist as a code tree | Price and entitlement keys are planned (`kiosk`, requires `pos`/`pos_crm`) but there is no artefact to sell |

The missing link is a **release + activation contract**: one signed record that says
"this installation, for this tenant, may run package X, version Y".

### 1.1 What this plan decides

1. **Packages are bought, apps are installed.** A package (`pos`, `crm`, `pos_crm`,
   `kiosk`) is a billing object; an app (`operit-pos`, `operit-crm`, `operit-kiosk`) is an
   artefact. `pos_crm` ships **two** artefacts under one subscription, not a third binary.
2. **Cloud is the source of truth for entitlement; the app keeps a signed, cached copy**
   so an offline till still opens (§4.3, §5.4).
3. **Every download is a release artefact with a checksum and a signature**, published by
   CI, never uploaded by hand (§8).
4. **KIOSK is the third app**, packaged from the same Tauri shell with a locked profile,
   device-scoped (not seat-scoped) entitlement (§7).
5. **The existing HMAC token remains the offline/Solo path** (`enforce: false` default
   stays). Cloud-connected Main installs upgrade to the signed entitlement bundle; the
   local token is not deleted, it is demoted to a fallback (§5.5).

---

## 2. Vocabulary

| Term | Meaning | Never means |
|---|---|---|
| **Package** | A sellable bundle: `pos`, `crm`, `pos_crm`, `kiosk` add-on | A binary |
| **App** | A shippable runtime: `operit-pos`, `operit-crm`, `operit-kiosk` | A package |
| **Release** | One app version, one channel, immutable once published | A build artefact (a release has many) |
| **Artefact** | One file for one OS/arch: `.exe`, `.msi`, `.dmg`, `.AppImage`, `.deb`, `.apk` | The release |
| **Installation** | One copy of an app on one machine, identified by a generated `installation_id` | A device (POS cloud has its own `devices` record) |
| **Enrolment** | Binding an installation to a tenant + package, approved once | Sign-in (a user is separate) |
| **Entitlement snapshot** | The signed JSON the app checks locally (§4.3) | An invoice |

Mapping:

| Package | Edition | Apps shipped | Seats | Devices | Entitlement keys (from platform plan §8.1) |
|---|---|---|---|---|---|
| `pos` | Standard · POS | `operit-pos` | 3 users | 2 terminals | `pos.catalog`, `pos.checkout`, `pos.shifts`, `pos.offline` |
| `crm` | Standard · CRM | `operit-crm` (web app; PWA installable) | 5 users | 0 | `crm.contacts`, `crm.pipeline`, `crm.tasks` |
| `pos_crm` | Pro · POS + CRM | `operit-pos` **and** `operit-crm` | 8 users | 2 terminals | union + `crm.shared_customer_record` |
| `kiosk` (add-on) | KIOSK | `operit-kiosk` | 0 users | 1 kiosk | `kiosk.ordering`, `kiosk.catalog_sync` |

A **Trial** is a subscription status on `pos` or `crm`, so it installs the Standard
artefact of that product; there is no trial build and no watermark (OD-6). The app reads
`package` from the snapshot, so a trial and a paid Standard tenant differ only in
`status` and `exp`, never in what is installed.

`crm` has no desktop installer because it is a web application. The download page still
offers it — as a **bookmark/PWA install** action, plus the API base URL and the SSO entry
point — so the page never shows an empty row for a paid package (§6.2).

---

## 3. Artefact matrix (measured vs target)

| App | Current truth | Target platforms | Packaging |
|---|---|---|---|
| `operit-pos` | `POS/main`, Tauri 2, `productName: "OPOS Main"`, identifier `com.mammhoud.opos-dev`, `targets: ["nsis"]`, Windows `installMode: currentUser`, custom `custom_installer.nsi`, `createUpdaterArtifacts: false` | Windows x64 (NSIS), macOS arm64 + x64 (`.dmg`, notarised), Linux x64 (`AppImage` + `.deb`) | Tauri bundler; per-platform config already split (`tauri.windows.conf.json`, `tauri.macos.conf.json`, `tauri.linux.conf.json`) |
| `operit-crm` | Django + Astro web app | any modern browser; PWA manifest | web deploy, not a bundle |
| `operit-kiosk` | does not exist | Windows x64 (NSIS, kiosk install mode), Linux x64 (`AppImage`) for tablets/embedded panels; Android via Tauri later | new Tauri profile `tauri.kiosk.conf.json` reusing `main`'s shell |

Rules:

- The identifier is part of the licence contract. `com.mammhoud.opos-dev` is a
  **development** identifier and must become `com.operit.pos` (and `com.operit.kiosk`,
  `com.operit.crm`) before the first public release; changing it later invalidates every
  installation record.
- One release per app + version + channel. A rebuild of the same version is a new
  **build number**, not a new version.
- Windows-only first (that is what exists). macOS/Linux artefacts are required before the
  download page advertises those platforms — the page derives its buttons from published
  artefacts, never from a hard-coded platform list.

---

## 4. Cloud linking

### 4.1 The identity chain

```text
Tenant (subscription owner)
  └── Subscription ── PlanVersion ── Entitlement rows        (platform plan §8)
        └── Seat (user)          └── Device (terminal/kiosk)
              └── User           └── Installation (one per machine)
                    └── Session  └── EntitlementSnapshot (signed, cached)
```

`Installation` is the only new first-class object the app owns. It is created on first
launch (UUIDv4 stored in the local SurrealKV/device table) and is stable across upgrades;
reinstall generates a new one and requires re-enrolment.

### 4.2 Enrolment (ENR-01…ENR-06)

Device-code flow, because a till may have no keyboard-friendly browser session and an
operator should not type a password on a counter.

| # | Step | Surface | Server rule |
|---|---|---|---|
| ENR-01 | App shows a short code + `operit.app/link` | app first-run screen | code is single-use, 10 min TTL, rate-limited per IP |
| ENR-02 | Operator signs in on the site, confirms the package and branch | `/link/` (site) | the session user must be tenant owner or admin |
| ENR-03 | Server mints installation credentials | `POST /apis/apps/enrol/confirm/` | binds `installation_id` → tenant, subscription, device; creates a `Device` row if absent; refuses when device limit is reached (409, limit named) |
| ENR-04 | App exchanges the code for tokens | `POST /apis/apps/enrol/token/` | returns short-lived access token (15 min) + refresh token (30 days, rotating) + the first signed snapshot |
| ENR-05 | App shows the package it activated | app header badge | package name and renewal date come from the snapshot, never from local config |
| ENR-06 | Operator can unlink the machine | `/profile/devices/` and `/admin-app/devices/` | unlinking revokes the refresh token family and the installation's device record; local data stays, app returns to read-only |

Enrolment never requires the operator to paste a licence key. The key-based flow remains
only for air-gapped installs (§5.5).

### 4.3 The entitlement snapshot

One JSON document, signed by the cloud with an **Ed25519** key, cached by the app:

```json
{
  "v": 1,
  "iss": "https://app.operit.com",
  "aud": "operit-pos",
  "sub": "installation:8f3c…",
  "tenant": "acme-retail",
  "package": "pos_crm",
  "plan_version": 7,
  "keys": { "pos.catalog": true, "pos.checkout": true, "crm.shared_customer_record": true },
  "limits": { "users": 8, "terminals": 2, "kiosks": 0 },
  "status": "active",
  "iat": 1763856000,
  "exp": 1766448000,
  "grace_until": 1767139200,
  "jti": "01JC…"
}
```

Rules:

- **Signed, not encrypted.** The app verifies the signature with a public key embedded in
  the binary; nothing secret ships in the installer.
- **`exp` is short (30 days) and refreshed on every successful heartbeat**; `grace_until`
  is `exp + 14 days` and is the only window in which an offline app keeps writing.
- The app never reads `Plan` or prices. It reads `keys` and `limits`.
- `status` mirrors the subscription state machine (`active`, `past_due`, `suspended`,
  `canceled`); the app maps it to UI states (§5.2) and never invents one.
- Snapshot verification is the **only** gate; the device clock is not trusted for
  expiry when a heartbeat is available (server time is carried in the response).

### 4.4 Heartbeat

`POST /apis/apps/heartbeat/` every 24 h (plus on launch, on network recovery, and before
a package-changing action). Body: installation id, app version, platform, a coarse health
summary (queue depth, last sync, printer state). Response: fresh snapshot, minimum
supported version, and any server-side command (`refresh_snapshot`, `revoke`,
`force_update`).

- Idempotent by `(installation, day)`; no per-beat rows in the hot path — one
  `InstallationHeartbeat` row per installation per day, pruned after 90 days.
- A revoked installation gets `401` + a signed `revoked` marker, and the app degrades to
  read-only/export (§5.3).
- Heartbeats are **not** a licence check for every sale. A till with no network must still
  sell (§5.4).

### 4.5 What syncs vs what stays local

| Data | Owner | Direction |
|---|---|---|
| Entitlement snapshot | cloud | cloud → app (signed) |
| Package, renewal date, limits | cloud | cloud → app |
| Catalog, sales, customers | app (offline-first, `outbox`) | app → cloud (existing POS sync) |
| Seat assignment | cloud | cloud → app (who may sign in) |
| Kiosk menu/config | cloud | cloud → kiosk (cached, last-known-good) |
| Crash/health telemetry | app | app → cloud, opt-in, no PII |

---

## 5. The plan check inside the app

### 5.1 Where it runs

A single Rust module — `main/src-tauri/src/licensing/cloud.rs` (new) next to the existing
local token code — exposes:

```rust
pub enum Gate { Open, Trial { days_left: u32 }, GraceReadOnly { until: i64 }, Locked { reason: LockReason } }
pub fn gate_for(app: AppId, now: SystemTime) -> Gate;      // pure, testable
pub fn snapshot() -> Option<VerifiedSnapshot>;             // cached, signature-checked
```

- `gate_for` is a **pure function of the verified snapshot + clock**; that is the unit
  under test, not the UI.
- The Tauri command layer maps `Gate` to routes/UI and emits one `license:state` event so
  the React shell renders from one store.
- Called on: launch (before the shell mounts), every heartbeat result, and before a
  package-gated action (`checkout` for POS, `submit order` for KIOSK).

### 5.2 Gate states

| State | Condition | What the operator sees | What still works |
|---|---|---|---|
| `open` | valid snapshot, `status=active`, `now < exp` | package badge | everything |
| `trial` | subscription `trialing` | "Trial · N days left", upgrade CTA | everything |
| `grace` | `exp <= now < grace_until` | persistent banner "Reconnect to confirm your plan" | everything, with a daily reminder |
| `grace_read_only` | `grace_until <= now`, or `status=suspended` | banner, export CTA | read, export, Z-report, refunds |
| `locked` | revoked, unenrolled, or tampered snapshot | activation/enrolment screen | nothing but export of the local DB |
| `upgrade_required` | app version < minimum for the package | blocking update screen | nothing |

`locked` never deletes data and never blocks export — a licence failure must not hold a
merchant's sales history hostage.

### 5.3 Tamper and abuse rules

- Snapshot signature verified on every read from cache; a snapshot whose signature fails
  is discarded and the app falls back to `grace_read_only` (or `locked` if none was ever
  valid).
- Rolling the system clock back beyond 48 h while in `grace` forces a heartbeat; the
  server's `Date` is authoritative.
- `installation_id` is bound to a device key generated at first launch and stored by the
  platform keystore (`tauri-plugin-stronghold` or OS keychain); copying the app folder to
  a second machine yields `locked` on the new machine.
- Refresh tokens rotate and are bound to `installation_id`; replay of an old refresh token
  revokes the family.

### 5.4 Offline is a feature, not an exception

A restaurant till with no internet is the normal case, so the plan-check must be
**permissive by default, strict only on evidence**:

1. Sale writes never depend on the gate being `open`; they depend on the local DB.
2. The gate decides **new** privileged actions only after `grace_until`.
3. Offline duration is visible in the UI ("Offline since 4 h") but is not itself a lock.
4. A 14-day grace window (configurable per plan) is the balance point: long enough for a
   bad week of connectivity, short enough that a cancelled subscription cannot run a
   business indefinitely.

### 5.5 Relationship to the existing HMAC licence

| Mode | Who uses it | Verification | Status |
|---|---|---|---|
| `local` (today) | Solo, air-gapped Main, demos | HMAC `OPOS1` token stored in `license_tokens`, generated on the same installation | Keep. Documented in `POS/main/docs/licensing.md`; unchanged |
| `cloud` (new) | any Main/KIOSK install that enrolled | Ed25519 snapshot + refresh token | New, this plan |
| `hybrid` | a cloud install that loses the cloud permanently | cloud snapshot until `grace_until`, then a locally generated fallback token only if the tenant owner explicitly issues an **offline unlock** from the site | New, opt-in, audited |

The `enforce` flag keeps its meaning per mode. A `cloud` install ignores
`licensing.yml` plans — prices and limits come from the snapshot, and the local file's
plan list is not rendered.

---

## 6. The download surface on the site

### 6.1 Routes

| Route | Purpose | Audience |
|---|---|---|
| `/download/` | one page, one row per **owned** package + a "try POS" row | signed-in customers; anonymous sees the trial row only |
| `/download/pos/` | POS: platform tabs, version, changelog, system requirements, checksum | `pos` / `pos_crm` |
| `/download/kiosk/` | KIOSK: prerequisites (needs POS), enrolment steps, kiosk-mode setup | `kiosk` |
| `/download/crm/` | CRM: open in browser, PWA install, API base, SSO entry | `crm` / `pos_crm` |
| `/download/thanks/` | post-purchase next step: enrol your first machine | after PUR-06 |
| `/link/` | device-code confirmation (ENR-02) | tenant owner/admin |
| `/releases/` | public changelog, no artefacts | everyone |

Static Astro routes with an authenticated data fetch; the Django road renders the same
payload through `blocks/download_*.html` (two-road rule).

### 6.2 Page design (theme primitives from platform plan §5)

| Block | Composition |
|---|---|
| Header | `h1` "Download Operit", one-line "Signed installers for the packages on your plan" |
| Package rows | one `Card` per owned package: name, `Badge` with plan, `Button` per published platform, `DataTable` of version/date/size/sha256 |
| Empty state | a paid package with no artefact → `Alert` info "Windows installer publishing this week", plus the changelog link (never a dead button) |
| Trial row | `Card` "Not a customer yet?" → POS trial (7 days, no card) with `Field` email |
| Requirements | `Accordion` per platform: OS, RAM, disk, ports, printer support |
| Trust row | `Badge` "Signed", "SHA-256 published", "Offline-first" |
| Help | `Accordion` FAQ: "Which package do I need?", "How do I move my licence to a new till?", "What happens offline?" |

Rules:

- Buttons are **rendered from published artefacts**; a platform with no artefact gets no
  button.
- Every download link is a **short-lived signed URL** (`302` to storage, 5 min TTL),
  scoped to the requesting tenant + artefact; the page never exposes a bucket path.
- Anonymous downloads are allowed only for the trial artefact, and are rate-limited by IP.
- The checksum is displayed next to the button and repeated in the file's `.sha256`
  sibling.

### 6.3 The link from purchase to install

PUR-06 (return from checkout) currently lands on `/subscribe/success/`. It gains one
step, and this is the fix for "I paid and got nothing":

1. success page → **"Enrol your first terminal"** primary CTA,
2. `/download/thanks/` with a 3-step strip: download → install → enter the 6-character code,
3. the code is generated by the app on first launch; the site's `/link/` page accepts it.

No email is required in the loop (email is a fallback link, not the mechanism).

### 6.4 Release channels and version policy

| Channel | Audience | Promotion |
|---|---|---|
| `stable` | everyone | manual promotion after the release gates (§8.3) |
| `beta` | opt-in per tenant | published automatically from `main` tags |
| `pinned` | tenants with a certified integration | admin-app selection; a pinned tenant is never force-updated |

- The heartbeat carries `minimum_supported_version`. Below it: `upgrade_required`.
- The app shows "Update available" (non-blocking) when a newer `stable` exists.
- `createUpdaterArtifacts` must be turned on and the updater keypair generated before
  auto-update can ship; until then the download page is the update path and the app links
  to it.

---

## 7. KIOSK — the third app

### 7.1 Why it is an app, not a page

KIOSK sells to the same tenant, enrols as a **device** (no user seat), and runs unattended
on hardware the merchant owns. It is therefore a separate artefact with a separate gate:

- package `kiosk` is an add-on: server refuses activation unless `pos` or `pos_crm` is
  active (`kiosk_requires_pos`), including on re-activation after a downgrade;
- limits: `kiosks: 1` per add-on unit; two kiosks = two add-on quantities (plan §8.1);
- its snapshot has `keys: kiosk.ordering`, `kiosk.catalog_sync` and **no** `pos.checkout`,
  so a degraded kiosk cannot open a till.

### 7.2 Runtime profile

| Concern | POS Main | KIOSK |
|---|---|---|
| Shell | Tauri window, decorated | Tauri fullscreen, `decorations: false`, `alwaysOnTop`, no devtools, no address bar |
| Auth | user session (PIN/email) | device session only; staff unlock via PIN for settings |
| Navigation | full app | three screens: menu → cart → pay/confirm, plus an idle reset (60 s) |
| Local store | SurrealKV full POS schema | the same store, restricted to catalog cache + orders queue |
| Printers | receipts, KDS | receipt only (optional), no cash drawer |
| Payments | tenders, refunds | tenders only, refunds disabled; card terminal hand-off optional |

### 7.3 Kiosk-mode hardening

1. Installer runs as a dedicated `operit-kiosk` OS user with shell replacement (Windows
   Assigned Access / Linux `.desktop` autologin).
2. The app refuses to start if it detects an interactive desktop session it did not
   create (`KIOSK_SHELL=1` env guard, set by the installer).
3. Escape hatch: 5-tap logo + staff PIN → maintenance menu (sync, printer test, exit).
4. Heartbeat every 15 min while idle; the screen shows an "out of service" state when the
   snapshot is `grace_read_only` and the catalog is stale beyond 24 h.

### 7.4 Packaging and rollout

- New Tauri config `main/src-tauri/tauri.kiosk.conf.json` (product name `OPOS Kiosk`,
  identifier `com.operit.kiosk`, `targets: ["nsis"]` first).
- Same Rust licensing module, different `AppId`; the kiosk build cannot present a POS
  gate and vice versa.
- Release artefacts named `operit-kiosk-<version>-<os>-<arch>.<ext>` so the release table
  is unambiguous without reading metadata.

### 7.5 KIOSK content pipeline

Menu/config is authored in the POS admin (cloud), published as a signed `kiosk.menu`
document with an ETag, and cached last-known-good. The kiosk never edits the menu; a
stale menu older than 24 h triggers a banner and, in `locked`, "out of service".

---

## 8. Release pipeline

### 8.1 What CI produces

For each app and version, one **release manifest** plus artefacts:

```json
{
  "app": "operit-pos",
  "version": "0.2.0",
  "build": 41,
  "channel": "stable",
  "min_supported": "0.2.0",
  "released_at": "2026-11-23T10:00:00Z",
  "artifacts": [
    { "os": "windows", "arch": "x64", "kind": "nsis", "file": "operit-pos-0.2.0-windows-x64.exe",
      "size": 84_123_456, "sha256": "…", "signature": "…" }
  ]
}
```

### 8.2 Signing and custody

| Thing | Algorithm | Where the key lives |
|---|---|---|
| Artefact signature | Windows Authenticode / Apple Developer ID + notarisation, Linux detached GPG | CI secret store; never in the repo |
| Entitlement snapshot | Ed25519 | cloud signing service; public key embedded in every app build |
| Download URL | HMAC-signed query (`tenant`, `artifact`, `exp`) | server env var, rotated quarterly |
| Updater manifest (later) | Tauri updater key | CI secret; public key in `tauri.conf.json` |

### 8.3 Release gates (DLV-R1…R6)

| ID | Gate | Pass criterion |
|---|---|---|
| DLV-R1 | App tests | `cargo test --lib` + `pnpm test` + `npx tsc --noEmit` green for the app |
| DLV-R2 | Gate logic | `gate_for` unit tests cover open/trial/grace/grace_read_only/locked/upgrade |
| DLV-R3 | Install smoke | fresh install on a clean Windows VM: launch → enrol → sell → restart offline → still sells |
| DLV-R4 | Signature | artefacts signed, `.sha256` published, signature verifies on the VM |
| DLV-R5 | Snapshot | a real snapshot verifies in the built binary; a tampered one is rejected |
| DLV-R6 | Page | download page lists the artefact for the owning tenant only; signed URL expires |

No artefact is published to `stable` unless R1–R6 pass in the same run; the manifest is
written by CI, not by a human.

### 8.4 Where artefacts live

Object storage behind the site (`/download/` never proxies bytes), one immutable key per
release: `releases/<app>/<version>/<build>/<file>`. Deletion is a tombstone, never a
delete — an old link must keep resolving for a pinned tenant.

---

## 9. Data model and API (server)

New Django app in the platform backend: `apps/apps_registry/` (avoid `apps.apps`).

| Model | Fields that matter | Notes |
|---|---|---|
| `App` | `slug` (`operit-pos`/`operit-crm`/`operit-kiosk`), `name`, `package_codes[]` | Seeded; one app can serve two packages |
| `Release` | `app`, `version`, `build`, `channel`, `min_supported`, `notes`, `published_at`, `state` (`draft`/`published`/`yanked`) | Immutable once published; yank hides it from new downloads |
| `Artifact` | `release`, `os`, `arch`, `kind`, `file`, `size`, `sha256`, `signature`, `storage_key` | Unique `(release, os, arch, kind)` |
| `Installation` | `id` (UUID), `tenant`, `app`, `package`, `device`, `os`, `version`, `first_seen`, `last_seen`, `state` | State: `pending`/`active`/`revoked` |
| `EnrolmentCode` | `code` (6 chars), `installation_id`, `expires_at`, `used_at` | Single use, hashed at rest |
| `InstallationToken` | `installation`, `token_hash`, `family`, `expires_at`, `revoked_at` | Rotating refresh families |
| `SnapshotIssue` | `installation`, `jti`, `issued_at`, `expires_at`, `plan_version` | Audit of what was signed, never the snapshot body |
| `DownloadEvent` | `installation?`, `tenant?`, `artifact`, `ip_hash`, `at` | Counts only; no user agent string |

APIs (all tenant-scoped, `Cache-Control: no-store` on personalised responses):

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/apis/apps/enrol/start/` | app → code |
| `POST` | `/apis/apps/enrol/confirm/` | site → bind installation |
| `POST` | `/apis/apps/enrol/token/` | code → tokens + snapshot |
| `POST` | `/apis/apps/heartbeat/` | refresh snapshot, collect health |
| `GET` | `/apis/apps/releases/?app=&channel=` | published releases for a tenant |
| `POST` | `/apis/apps/download/` | mint a signed URL for one artefact |
| `POST` | `/apis/apps/unlink/` | revoke an installation |
| `GET` | `/apis/admin/installations/` | admin workspace list (platform plan §7.6) |

Guard rails reused from platform plan §8: entitlements are server-side, `kiosk` requires
`pos`, a suspended tenant keeps read-only, and no response body carries a provider secret.

---

## 10. Admin workspace additions (platform plan §7.6)

| Pane | Contents |
|---|---|
| Releases | per app: version table, channel, publish/yank, artefact list with checksum status |
| Installations | fleet table: tenant, app, package, version, last heartbeat, state, unlink action |
| Downloads | counts per artefact per week, failed link count (404/403), top tenants |
| Enrolments | pending codes, expired codes, refusal reasons (device limit) |

These are FlyonUI surfaces and therefore **platform-only** (guard rails in platform plan
§7.5). The public download page is Astro + Django partials, theme-native.

---

## 11. Security review — the cases that must be true

| # | Case | Requirement |
|---|---|---|
| SEC-1 | Snapshot forgery | Ed25519 verify with embedded public key; no symmetric secret in the binary |
| SEC-2 | Copy install to another machine | keystore-bound installation key; second machine is `locked` |
| SEC-3 | Clock rollback | server `Date` wins inside grace; >48 h rollback forces heartbeat |
| SEC-4 | Shared download link | signed URL is tenant+artefact scoped, 5 min TTL |
| SEC-5 | Revoked tenant keeps selling | revocation reaches the app by heartbeat; with no network, grace ends at `grace_until` |
| SEC-6 | Kiosk runs without POS | server refuses activation; snapshot has no `pos.checkout` key |
| SEC-7 | Installer tampering | code signing + published sha256; the download page shows both |
| SEC-8 | Download scraping | anonymous trial rate-limited; paid artefacts require auth |
| SEC-9 | Leaked refresh token | rotating families, replay revokes the family |
| SEC-10 | PII in telemetry | heartbeats carry counts/health only; no customer names, no sale contents |

---

## 12. Phases

| Phase | Deliverable | Depends on | Exit |
|---|---|---|---|
| **D0** | Decide identifiers (`com.operit.*`), signing accounts, snapshot key custody, grace length | — | decisions recorded here |
| **D1** | `apps/apps_registry/` models + APIs + `manage.py seed_apps`; Ed25519 snapshot issuer | D0 | API tests green; a snapshot verifies in a Rust unit test |
| **D2** | POS app: enrolment screen, `gate_for`, heartbeat, package badge, grace banner | D1 | install → enrol → sell → offline → reconnect on a VM |
| **D3** | Download surface: `/download/*`, `/link/`, signed URLs, release manifest | D1, platform P3a primitives | page renders from artefacts; owning tenant downloads; stranger gets 403 |
| **D4** | KIOSK profile: `tauri.kiosk.conf.json`, locked shell, device gate, kiosk menu cache | D2, POS catalog publish | kiosk enrols as a device, refuses activation without POS |
| **D5** | CI release job, code signing, `createUpdaterArtifacts`, changelog, beta channel | D0, D4 | `stable` publishes only through gates DLV-R1…R6 |

Sequencing note: D1 is independent of the platform restyle; D3 needs the platform P0/P3a
primitives (`Card`, `Tabs`, `DataTable`, `Alert`), so it runs after the first component
wave, not before.

---

## 13. Acceptance criteria

| ID | Criterion |
|---|---|
| DLV-01 | A tenant on `pos` sees exactly one POS installer per published platform on `/download/`, and no KIOSK row |
| DLV-02 | A tenant on `pos_crm` sees POS **and** CRM rows under one subscription |
| DLV-03 | A tenant on `kiosk` without `pos`/`pos_crm` cannot activate the kiosk (server 409, limit named) |
| DLV-04 | Enrolment completes in under 60 s from installer launch to first sale, on a clean VM |
| DLV-05 | Killing the network for 14 days still allows sales; day 15 is read-only, not locked |
| DLV-06 | A copied installation folder lands `locked` on the second machine |
| DLV-07 | A edited snapshot (`keys` flipped) is rejected on the next launch |
| DLV-08 | Revoking an installation takes effect at the next heartbeat and never deletes sales data |
| DLV-09 | Every published artefact has a sha256 and a valid signature; the page shows both |
| DLV-10 | A signed download URL expires in 5 min and cannot be reused by another tenant |
| DLV-11 | A released version below `min_supported` shows `upgrade_required`, with a working download link |
| DLV-12 | KIOSK runs fullscreen, resets after 60 s idle, and refuses to open a till |
| DLV-13 | Admin "Installations" lists every machine with app, package, version and last heartbeat |
| DLV-14 | No secret (signing key, provider key, refresh token) appears in an installer, a page body or a log line |

---

## 14. Verification commands

```bash
# platform backend (new registry app)
cd Clients/platform/backend
python manage.py test apps.apps_registry -v 2
python manage.py makemigrations --check --dry-run

# POS desktop gate logic + app tests
cd POS/main
cargo test --lib licensing
pnpm test
npx tsc --noEmit

# download surface
cd Clients/platform/frontend
bun node_modules/astro/astro.js check
bunx playwright test e2e/download.spec.ts
```

A green unit run is not a release gate; DLV-R3 (clean-VM install smoke) is the gate that
proves the thing a customer actually receives.

---

## 15. Open decisions

| # | Decision | Default if nobody decides |
|---|---|---|
| OD-1 | Hosted origin for the registry: platform backend vs POS `cloud-server` (which already has tenants/devices) | `cloud-server` owns installations; the platform site reads it through one API — avoids a second tenancy model |
| OD-2 | Snapshot TTL and grace length (30 d / 14 d proposed) | 30 d / 14 d |
| OD-3 | CRM desktop shell: web-only, or a thin Tauri wrapper later | web-only; PWA install offered on `/download/crm/` |
| OD-4 | macOS/Linux release scope in the first public release | Windows only; the page shows Windows and says so |
| OD-5 | Whether `pos_crm` installs one binary with a mode switch or two apps | two apps (POS + CRM web); one binary would couple release cadence |
| OD-6 | Trial artefact watermarking | none; trial is time-boxed by the snapshot, not by the build |

---

## 16. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Offline grace too short | Merchant cannot sell after a connectivity outage — the worst possible failure | 14-day grace, read-only instead of locked, export always available |
| Offline grace too long | A cancelled subscription keeps operating | `grace_until` is signed and bounded; revocation shortens it on the next heartbeat |
| Signing keys in CI | Every installer becomes forgeable | secret store + per-run signing, public keys only in the repo |
| Windows-only release | macOS/Linux buyers see a dead page | the page renders from artefacts; unsupported platforms show an honest note |
| Two tenancy models (platform vs cloud-server) | Duplicate tenants, split reporting | OD-1 decides one owner before D1 |
| KIOSK scope creep | It becomes a second POS | the kiosk snapshot deliberately lacks `pos.checkout`; three screens only |
| Release cadence coupling (POS + KIOSK in one repo) | A kiosk fix forces a till release | separate Tauri configs, versions and release rows per app |
