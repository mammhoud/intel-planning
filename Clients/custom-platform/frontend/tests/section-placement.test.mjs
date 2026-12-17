/**
 * Section-placement & seeded-content tests.
 *
 * Proves, against the *built* HTML (the real artifact the browser gets),
 * that the static site renders the content seeded by the Wagtail backend
 * (apps/pages/management/commands/seed_pages.py) and that each page shows
 * exactly the sections its design intends:
 *
 *   - `/`            (Home)     — hero + CTA; no course preview, no FAQ dump
 *   - `/about/`      (About)    — the full document: hero, stats, testimonials, faq, cta
 *   - `/services/benefits/`     — full document like About
 *   - `/products/`   (Tools)    — the four-product catalogue with logo marks
 *   - `/products/<slug>/`       — one tool product page per catalogue entry
 *   - `/pricing/`               — per-product editions + a pointer to /faq/
 *   - `/brand/`                 — four identity boards, one per catalogue product
 *   - `/contact/`, `/faq/`, `/privacy/`, `/blog/` — seeded contact methods / FAQ / legal / posts
 *   - `/projects/`, `/features/` — legacy routes that permanently redirect
 *
 * Because the frontend is API-driven (src/lib/api.ts), the build bakes the
 * backend's seeded content in at build time. The Django backend must be
 * reachable on :8074 (`cd backend && make dev`) so the build fetches real
 * seeded data — otherwise this suite fails with a clear message.
 *
 * Run:  npm test
 */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

// The Astro build fetches all content from the backend. Require it so the
// assertions run against seeded data, not silent fallbacks.
function backendReachable() {
  try {
    const res = execSync('curl -sf -o /dev/null http://localhost:8074/apis/pages/home/', { stdio: 'pipe' });
    return res !== null;
  } catch {
    return false;
  }
}
if (!backendReachable()) {
  throw new Error(
    'The Django backend is not reachable on http://localhost:8074. ' +
    'Start it first (cd Clients/custom-platform/backend && make dev) so the build bakes seeded content.',
  );
}

// Build once before the suite so assertions run against a fresh dist/.
execSync('bun run build', { cwd: root, stdio: 'pipe' });

const dist = join(root, 'dist');
function readPage(...segments) {
  return readFileSync(join(dist, ...segments), 'utf8');
}

const home = readPage('index.html');
const about = readPage('about', 'index.html');
const benefits = readPage('services', 'benefits', 'index.html');
const legacyFeatures = readPage('features', 'index.html');
const products = readPage('products', 'index.html');
const projects = readPage('projects', 'index.html');
const contact = readPage('contact', 'index.html');
const faq = readPage('faq', 'index.html');
const privacy = readPage('privacy', 'index.html');
const blog = readPage('blog', 'index.html');
const pricing = readPage('pricing', 'index.html');
const services = readPage('services', 'index.html');
const brand = readPage('brand', 'index.html');
const webinars = readPage('webinars', 'index.html');
const webinarDetail = readPage('webinars', 'ship-django-products', 'index.html');
const shop = readPage('shop', 'index.html');
const blogDoc = readPage('blog', 'why-landing-pages-as-documents', 'index.html');
const blogHtmx = readPage('blog', 'htmx-fragments-vs-json-apis', 'index.html');
const advancedBlog = readPage('blog', 'advanced-content-architecture', 'index.html');
const htmlSampleBlog = readPage('blog', 'html-component-render-preview', 'index.html');

// The dummy-brand tool catalogue — the four products the seed publishes.
const CATALOG = [
  { slug: 'signalroom', title: 'Signalroom' },
  { slug: 'runbook', title: 'Runbook' },
  { slug: 'seatmap', title: 'Seatmap' },
  { slug: 'debrief', title: 'Debrief' },
];

// Sections seeded only for the full-document pages — must NOT appear on the
// slim home page. ("data unavailable" cards are a defect, not a section.)
// Titles mirror seed_pages.py (in-code DEFAULT_ABOUT_SECTIONS + the restored
// events content in seed_data/events_content.json, which overwrites them).
const fullDocumentMarkers = [
  'Built for steady growth',               // stats section title
  'Built by one engineer, for real teams', // features section title
  'Designed around the people using it',   // testimonials section title
  'Sarah Mitchell',                        // seeded testimonial author
  'What a seat, a table and a season cost', // pricing section title
  '>503<',                                 // ContentError cards must never render
];

test('home is a focused hero + CTA entry page with seeded hero/CTA', () => {
  assert.match(home, /Business events, built around/);
  assert.match(home, /Talk to us|Get started/i);
  // The home page is the entry point, not a document — the full-document
  // sections belong to /about/ and /services/benefits/.
  for (const marker of fullDocumentMarkers) {
    assert.ok(!home.includes(marker), `home should NOT carry the document section: ${marker}`);
  }
});

test('about carries the full seeded document', () => {
  for (const marker of fullDocumentMarkers.slice(0, 5)) {
    assert.ok(about.includes(marker), `about should contain: ${marker}`);
  }
  assert.match(about, /Events people remember, and awards worth keeping/);
});

test('services benefits subpage is a full document like about', () => {
  // The legacy /features/ payload — now served at /services/benefits/.
  assert.match(benefits, /What the platform includes/);
  assert.match(benefits, /Courses, enrolment, progress, the CMS, the assistant/);
  // Same document sections About carries (DEFAULT_ABOUT_SECTIONS).
  assert.match(benefits, /Built for steady growth/);
});

test('products is the tool catalogue: one card per seeded product', () => {
  assert.match(products, /Tools we run the room on/);
  // Logo marks + per-product cards render.
  assert.match(products, /product-logo/);
  for (const { slug, title } of CATALOG) {
    assert.ok(
      products.includes(`/products/${slug}/`),
      `products should link to the catalogue entry: /products/${slug}/`,
    );
    assert.ok(products.includes(title), `products should name the product: ${title}`);
  }
  // Seeded CTA (full-document pages close with the about-style CTA).
  assert.match(products, /Built in the open, shipped as HTML|Talk to us/);
});

test('every product page renders its seeded hero, body and editions', () => {
  for (const { slug, title } of CATALOG) {
    const page = readPage('products', slug, 'index.html');
    assert.ok(page.includes(title), `/products/${slug}/ should name the product`);
    assert.match(page, /editions/i);
    // No product page may ship a ContentError card in place of content.
    assert.ok(!page.includes('>503<'), `/products/${slug}/ must not render an error card`);
  }
});

test('projects is a permanent redirect to the merged products catalog', () => {
  // The legacy route now redirects — Astro emits a meta-refresh document.
  assert.match(projects, /redirect/i);
  assert.match(projects, /\/products/);
});

test('features redirects to the benefits subpage under services', () => {
  // Benefits moved under Services — the legacy /features/ route emits a
  // meta-refresh redirect document to /services/benefits/.
  assert.match(legacyFeatures, /redirect/i);
  assert.match(legacyFeatures, /\/services\/benefits\//);
});

test('contact shows seeded contact methods + topic choices', () => {
  assert.match(contact, /We'd love to hear from you/);
  // The author address (W4: custom-platform@gmail.com was retired).
  assert.match(contact, /operit\.softwares@gmail\.com/);
  assert.match(contact, /\+1 \(555\) 010-2030/);
  // The topic select offers the real event/tool choices.
  for (const topic of ['Attend an event', 'Run an event with us', 'Book a tool', 'Award night']) {
    assert.ok(contact.includes(topic), `contact should offer the topic: ${topic}`);
  }
});

test('faq page shows the seeded FAQ items', () => {
  assert.match(faq, /Frequently Asked Questions/);
  // The FAQ accordion groups questions; at least the seeded categories render.
  for (const group of ['Platform', 'Resources', 'Community']) {
    assert.ok(faq.includes(group), `faq should group questions under: ${group}`);
  }
});

test('privacy page renders its legal document', () => {
  // The Astro privacy page ships its own full legal policy; the backend seeds
  // a short RichText body used by the backend render only.
  assert.match(privacy, /What we collect/);
  assert.match(privacy, /Cookies and consent/);
  assert.match(privacy, /When you accept, no additional data is collected/);
  assert.match(privacy, /Your rights/);
});

test('blog page shows the seeded post grid', () => {
  assert.match(blog, /Ideas from real launches/);
  // Grid cards carry the current seeded titles (seed_pages.py renamed the
  // posts while keeping their stable slugs).
  assert.match(blog, /A fast first visit is a product decision/);
  assert.match(blog, /Designing bilingual journeys without duplication/);
  assert.match(blog, /monorepo-six-products/);
});

test('pricing page shows the products it prices and points at the FAQ', () => {
  assert.match(pricing, /What a seat, a table and a season cost/);
  // Editions link back to the catalogue products.
  for (const { slug } of CATALOG) {
    assert.ok(pricing.includes(`/products/${slug}/`), `pricing should link to: /products/${slug}/`);
  }
  // Hidden products are not tabbed — the catalogue above is the source of truth.
  assert.ok(!pricing.includes('/products/ceptor-ai/'), 'pricing should not link to hidden products');
  // FAQ is deduplicated — pricing points buyers to the dedicated page.
  assert.ok(!pricing.includes('Frequently asked questions'), 'pricing should NOT contain a duplicate FAQ section');
  assert.match(pricing, /Read the FAQ/);
  assert.match(pricing, /\/faq\//);
});

test('services page shows the three service lines + build-as-you-go process', () => {
  // Mirrors the backend contract in apps/pages/tests.py::test_services_carries_offering_and_process.
  assert.match(services, /Conferences, webinars and award nights/);
  for (const line of ['Conferences', 'Webinars', 'Award nights']) {
    assert.ok(services.includes(line), `services should contain line: ${line}`);
  }
  assert.match(services, /Three ways to put on the day/);
  // The production process: brief → programme → host → publish.
  assert.match(services, /How an event runs/);
  for (const step of ['Brief', 'Programme', 'Publish']) {
    assert.ok(services.includes(step), `services should contain step: ${step}`);
  }
});

test('brand page renders the identity system: one board per catalogue product', () => {
  assert.match(brand, /One family, four marks/);
  // Each board's essence line comes from GET /apis/brand/.
  for (const essence of [
    'The room, answered.',
    'The running order, held.',
    'Every guest, placed.',
    'What the room said, on the record.',
  ]) {
    assert.ok(brand.includes(essence), `brand should contain essence: ${essence}`);
  }
  // Brand story labels + construction notes are present.
  assert.match(brand, /construction/);
  assert.match(brand, /palette/);
  // The palette is driven by the spec — brand accent swatch + shared system
  // tokens render on every board (brand-swatch chips with token titles).
  assert.match(brand, /brand-swatch/);
  for (const token of ['title="paper"', 'title="ink"', 'title="line"']) {
    assert.match(brand, new RegExp(token.replace(/[/\\^$*+?.()|[\]{}]/g, '\\$&')));
  }
});

test('webinars library lists the seeded webinar catalog', () => {
  assert.match(webinars, /The webinar library/);
  for (const slug of [
    'ship-django-products',
    'wagtail-content-operations',
    'progressive-enhancement-forms',
  ]) {
    assert.ok(webinars.includes(slug), `webinars should list the seeded session: ${slug}`);
  }
  // Replay/enrol affordances are part of the library card contract.
  assert.match(webinars, /replay|reserve|watch/i);
});

test('webinar detail page renders the seeded session', () => {
  assert.match(webinarDetail, /ship-django-products|Shipping Django products/i);
  assert.ok(!webinarDetail.includes('>503<'), 'webinar detail must not render an error card');
});

test('shop page renders the storefront', () => {
  assert.match(shop, /Buy the products|Shop/i);
  assert.ok(!shop.includes('>503<'), 'shop must not render an error card');
});

test('blog post detail pages render seeded bodies and link back to /blog', () => {
  for (const page of [blogDoc, blogHtmx, advancedBlog, htmlSampleBlog]) {
    assert.match(page, /\/blog\/?("|')/);            // breadcrumb / back link
    assert.ok(!page.includes('>503<'), 'a post must not render an error card');
    assert.ok(page.length > 20000, 'a post renders its full document, not a stub');
  }
});

test('HTML component blog sample exposes code, render preview, and collected variants', () => {
  assert.match(htmlSampleBlog, /<pre/);
  assert.match(htmlSampleBlog, /<code/);
  assert.match(htmlSampleBlog, /preview|render/i);
});

test('brand boards come from the brand API, not a frontend join', async () => {
  // The page maps boards data; nothing hardcodes a product name in the page
  // body beyond the intro sentence the API does not own. Every catalogue
  // link rendered on the page must be a board href published by
  // GET /apis/brand/ — a frontend-side join over the product list is the
  // drift this guards.
  const res = await fetch('http://localhost:8074/apis/brand/');
  assert.equal(res.status, 200, 'the brand API must be reachable');
  const { boards } = await res.json();
  assert.ok(boards.length > 0, 'the API must publish at least one board');

  const apiHrefs = new Set(boards.map((board) => board.href));
  const linked = [...brand.matchAll(/\/products\/([a-z0-9-]+)\//g)].map((m) => `/products/${m[1]}/`);
  const orphans = [...new Set(linked)].filter((href) => !apiHrefs.has(href));
  assert.equal(orphans.length, 0, `brand links not backed by the API: ${orphans.join(', ')}`);

  // Board names + essences on the page are the API strings, not page literals.
  for (const board of boards) {
    assert.ok(brand.includes(board.name), `brand should name the board: ${board.name}`);
    assert.ok(brand.includes(board.essence), `brand should quote the essence: ${board.essence}`);
  }
});

test('home conversion layer and related reading come from the backend', () => {
  // The render-mode island reports whichever road the backend is configured
  // for (FUSION_RENDER_FIRST in .env → data-api here, fusion-render when on).
  assert.match(home, /data-api|fusion-render/);
  // Related reading is a seeded home section (blog block), not a hardcoded list.
  assert.match(home, /Go deeper before you decide/);
  assert.ok(!home.includes('data unavailable'), 'home must not fall back to placeholder content');
});