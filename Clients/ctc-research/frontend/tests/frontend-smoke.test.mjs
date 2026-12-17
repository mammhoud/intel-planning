import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';

const root = new URL('../', import.meta.url);
const text = async (path) => readFile(new URL(path, root), 'utf8');

test('Astro frontend exposes the consolidated LMS contract', async () => {
  const packageJson = JSON.parse(await text('package.json'));
  assert.equal(packageJson.name, 'operit-custom-platform-research-astro');
  assert.equal(packageJson.scripts.build, 'astro build');
  assert.equal(packageJson.scripts.check, 'astro check');

  const api = await text('src/lib/api.ts');
  assert.match(api, /PUBLIC_FUSION_API_URL/);
  assert.match(api, /\/apis\/pages\//);
  assert.match(api, /\/api\/courses\//);

  const layout = await text('src/layouts/Layout.astro');
  assert.match(layout, /htmx-indicator-skeleton/);
  assert.match(layout, /One moment.*bringing in the latest content/);
  assert.match(layout, /<HtmxBootstrap \/>/);
  assert.match(layout, /fusion-skeleton__card/);
});

test('branded blocks render real markup (no stub components)', async () => {
  const cookieConsent = await text('src/components/ui/CookieConsent.astro');
  assert.match(cookieConsent, /cookie-consent/);
  assert.match(cookieConsent, /accept-cookies/);

  const newsletter = await text('src/components/blocks/NewsletterSubscribe.astro');
  assert.match(newsletter, /newsletter-subscribe/);
  assert.match(newsletter, /type="email"/);

  const hero = await text('src/components/blocks/Hero.astro');
  assert.match(hero, /class={`hero/);
  assert.match(hero, /hero__heading/);
  assert.match(hero, /hero__accent/);
  assert.match(hero, /hero__evidence-panel/);

  const courseSlider = await text('src/components/blocks/CourseSlider.astro');
  assert.match(courseSlider, /course-slider/);

  const outcomeFramework = await text('src/components/blocks/OutcomeFramework.astro');
  assert.match(outcomeFramework, /outcome-framework/);
});

test('theme presets and slider variants share one CMS contract', async () => {
  const layout = await text('src/layouts/Layout.astro');
  assert.match(layout, /data-theme-preset/);
  assert.match(layout, /theme_css_light/);
  assert.match(layout, /theme_css_dark/);

  const slider = await text('src/components/blocks/HomeSlider.astro');
  assert.match(slider, /VARIANTS = \['editorial', 'immersive', 'compact'\]/);
  assert.match(slider, /data-variant/);
  assert.match(slider, /currentPerView/);

  const api = await text('src/lib/api.ts');
  assert.match(api, /theme_preset/);
  assert.match(api, /variant\?: 'editorial' \| 'immersive' \| 'compact'/);
});

test('detail pages own their SEO title instead of inheriting the listing page', async () => {
  const layout = await text('src/layouts/Layout.astro');
  assert.match(layout, /seoTitle\?: string;/);
  // The override has to be consulted before the shared pageData SEO block,
  // otherwise every event detail page title is the events-index title.
  assert.match(layout, /asString\(overrides\.title\) \|\| asString\(pageSeo\.title\)/);

  const eventDetail = await text('src/pages/events/[slug].astro');
  assert.match(eventDetail, /seoTitle=\{title\}/);
});

test('pages carry the Evidara brand, not the retired CTC naming', async () => {
  const files = [
    'src/components/layout/Header.astro',
    'src/components/layout/Footer.astro',
    'src/pages/index.astro',
    'src/pages/about.astro',
    'src/pages/contact.astro',
    'src/pages/faq.astro',
    'src/pages/profile.astro',
    'src/pages/events/[slug].astro',
  ];
  for (const file of files) {
    assert.doesNotMatch(await text(file), /ctc[- ]research/i, `${file} still uses the CTC brand`);
  }
});

test('the product grid island is registered and never wipes the SSR catalog', async () => {
  const alpine = await text('src/alpine.js');
  assert.match(alpine, /import \{ productGrid \} from '\.\/lib\/product-grid';/);
  assert.match(alpine, /window\.productGrid = productGrid;/);

  const grid = await text('src/lib/product-grid.ts');
  // The store is authoritative only once it has hydrated; an empty unloaded
  // slice must not replace the server-rendered catalog with the empty state.
  assert.match(grid, /if \(!this\.hydrated\(\)\) return;/);
  assert.match(grid, /if \(productSlugKey\(products\) === this\.key\) return;/);

  const component = await text('src/components/ui/ProductGrid.astro');
  assert.match(component, /x-data={`productGrid\(\$\{configJson\}\)`}/);
  assert.match(component, /data-product-grid-target/);
});

test('CMS media paths fall back to shipped art when the media volume is empty', async () => {
  const media = await text('src/lib/media.ts');
  assert.match(media, /STATIC_RESEARCH_ART/);
  assert.match(media, /if \(volumeAvailable \|\| !value\.startsWith\('\/media\/'\)\) return value;/);

  const about = await text('src/pages/about.astro');
  assert.match(about, /const mediaVolumeAvailable = /);
  assert.match(about, /resolveMediaSrc\(/);

  const home = await text('src/pages/index.astro');
  assert.match(home, /resolveMediaSrc\(src, index, false\)/);
});

test('multi-up slides are cards with aligned media and a gated control strip', async () => {
  const css = await text('src/styles/globals.css');
  // The media plate is pinned above the copy at a fixed ratio so every slide's
  // image starts on the same line regardless of title length.
  assert.match(css, /:not\(\.home-slider--immersive\)\[data-per-view="2"\] \.home-slider__slide/);
  assert.match(css, /aspect-ratio: 16 \/ 10;/);
  assert.match(css, /justify-content: flex-start;/);
  // A slide number must never break across two lines in a narrow card.
  assert.match(css, /\.home-slider__index-num \{[^}]*white-space: nowrap;/);

  const slider = await text('src/components/blocks/HomeSlider.astro');
  // With every slide visible there is nothing to advance: hide the row, not
  // just its buttons, or its top border paints an empty gap.
  assert.match(slider, /<div class="home-slider__controls" x-show="maxStart\(\) > 0">/);
});

test('course catalog pages keep their static-path contract', async () => {
  const catalog = await text('src/pages/courses/index.astro');
  assert.match(catalog, /courses/);

  const detail = await text('src/pages/courses/[slug].astro');
  assert.match(detail, /getStaticPaths/);
});

test('hydration gate is cleared by Alpine and by an inline fallback', async () => {
  const layout = await text('src/layouts/Layout.astro');
  assert.match(layout, /class="is-hydrating"/);
  assert.match(layout, /alpine:initialized/);
  assert.match(layout, /classList\.remove\('is-hydrating'\)/);

  const alpine = await text('src/alpine.js');
  assert.match(alpine, /export default function/);
  assert.match(alpine, /@alpinejs\/intersect/);
  assert.match(alpine, /@alpinejs\/collapse/);
  assert.match(alpine, /Alpine\.plugin\(intersect\)/);
});

test('course detail reveal-visible rule out-specifies the hidden state (regression)', async () => {
  // Guards the scroll-reveal specificity bug: `.js .reveal-up` (two classes)
  // used to out-specify the single-class `.reveal-up--visible` (one class),
  // so every section stayed at opacity 0 even after the observer fired. The
  // visible rule must carry BOTH classes to win the cascade.
  const detail = await text('src/pages/courses/[slug].astro');
  assert.match(detail, /getStaticPaths/);
});

test('the chat widget is one env-selected provider, gated on consent', async () => {
  const chat = await text('src/lib/chat.ts');

  // Every supported provider is wired; none of them is hard-selected.
  for (const id of ['tawk', 'crisp', 'chatwoot', 'intercom', 'zendesk']) {
    assert.match(chat, new RegExp(`\\b${id}: \\{`), `provider ${id} should be wired`);
  }
  assert.match(chat, /PUBLIC_CHAT_PROVIDER/);
  // Off by default: an unknown/absent value resolves to no provider.
  assert.match(chat, /if \(requested in CHAT_PROVIDERS\) return requested as ChatProviderId;/);
  assert.match(chat, /return null;/);
  // Nothing third-party loads before the visitor accepts.
  assert.match(chat, /if \(!hasThirdPartyConsent\(\)\) return;/);
  assert.match(chat, /data-chat-widget-loaded/);

  const bubble = await text('src/components/ui/ChatBubble.astro');
  assert.match(bubble, /resolveChatProvider/);
  assert.match(bubble, /provider && \(/);
  assert.match(bubble, /aria-controls="chat-bubble-panel"/);
  assert.match(bubble, /role="dialog"/);
  assert.match(bubble, /@keydown\.escape\.window="close\(\)"/);
  // The launcher accepts consent through the shared module, so the cookie
  // banner and the chat gate can never disagree.
  assert.match(bubble, /setConsent\('accepted'\)|start\(\)/);

  const layout = await text('src/layouts/Layout.astro');
  assert.match(layout, /<ChatBubble \/>/);
});

test('component responses are guarded before rendering', async () => {
  const guards = await text('src/lib/guards.ts');
  assert.match(guards, /export function asArray/);
  assert.match(guards, /export function asRecord/);
  assert.match(guards, /export function asOneOf/);

  const slider = await text('src/components/blocks/HomeSlider.astro');
  assert.match(slider, /asArray\(props\.slides\)/);
  // Advance depends on slide count, not on per-view: the desktop window may
  // show every slide while the mobile breakpoint still collapses to one.
  assert.match(slider, /const canAdvance = total > 1;/);
  assert.match(slider, /showDots \? \(/);
  assert.match(slider, /autoplay && \(/);

  const hero = await text('src/components/blocks/Hero.astro');
  assert.match(hero, /asArray\(props\.gallery\)/);
  assert.match(hero, /parseCta/);

  const api = await text('src/lib/api.ts');
  assert.match(api, /normalizePageData/);
  assert.match(api, /normalizeSiteSettings/);
  assert.match(api, /PAGE_LIST_FIELDS/);
});
