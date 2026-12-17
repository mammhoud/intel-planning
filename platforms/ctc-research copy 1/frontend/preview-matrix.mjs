/**
 * Operit Custom Platform Research — theme preset × slider variant matrix.
 *
 * Captures the two CMS-driven visual systems the theme work introduced:
 *
 *   1. Site theme presets (`SiteSettings.theme_preset`) on the home page and on
 *      the events index — same page, three palettes.
 *   2. The home research slider (`HomePage.slider_variant` × `slider_per_view`),
 *      all nine combinations, measured so alignment regressions are visible in
 *      the report and not only in the screenshots.
 *
 * The dev frontend caches page/site payloads for 30s (`lib/api.ts` TTL), so each
 * mutation is followed by a cache wait before the next capture. Original CMS
 * values are restored at the end, including on failure.
 *
 * Usage:  node preview-matrix.mjs [FRONTEND_URL] [OUT_DIR]
 */
import { chromium } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const FRONTEND = (process.argv[2] || 'http://127.0.0.1:3003').replace(/\/$/, '');
const OUT_DIR = path.resolve(process.argv[3] || '/tmp/operit-custom-platform-matrix');
const SHOTS = path.join(OUT_DIR, 'shots');
const BACKEND = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../backend');
const CACHE_WAIT = 31_500;

mkdirSync(SHOTS, { recursive: true });

const VARIANTS = ['editorial', 'immersive', 'compact'];
const PER_VIEWS = [1, 2, 3];
const THEMES = ['clinical', 'editorial', 'high-contrast'];

function django(code) {
  return execFileSync('uv', ['run', 'python', 'manage.py', 'shell', '-c', code], {
    cwd: BACKEND,
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe'],
  }).trim();
}

const READ_STATE = `
import json
from apps.content.models.settings import SiteSettings
from apps.content.models.pages.home import HomePage
home = HomePage.objects.filter(slug="home").first()
settings = SiteSettings.objects.first()
print(json.dumps({
    "variant": home.slider_variant if home else None,
    "per_view": home.slider_per_view if home else None,
    "theme": settings.theme_preset if settings else None,
}))
`;

const original = JSON.parse(django(READ_STATE).split('\n').pop());
console.log('original CMS state:', original);

const setState = (patch) => {
  const parts = [];
  if (patch.variant && patch.per_view) {
    parts.push(`home.slider_variant = "${patch.variant}"`);
    parts.push(`home.slider_per_view = ${patch.per_view}`);
    parts.push('home.save(update_fields=["slider_variant", "slider_per_view"])');
  }
  if (patch.theme) {
    parts.push(`settings.theme_preset = "${patch.theme}"`);
    parts.push('settings.save(update_fields=["theme_preset"])');
  }
  django(`
from apps.content.models.settings import SiteSettings
from apps.content.models.pages.home import HomePage
home = HomePage.objects.filter(slug="home").first()
settings = SiteSettings.objects.first()
${parts.join('\n')}
print("ok")
`);
};

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
await context.addInitScript(() => localStorage.setItem('ctc_consent', 'declined'));
const page = await context.newPage();
const captures = [];

async function open(url) {
  // `cms_preview` bypasses nothing itself; the CMS caches do, after CACHE_WAIT.
  await page.goto(`${FRONTEND}${url}`, { waitUntil: 'networkidle', timeout: 60_000 });
  await page.waitForTimeout(900);
}

async function themeTokens() {
  return page.evaluate(() => {
    const root = getComputedStyle(document.documentElement);
    const body = getComputedStyle(document.body);
    const header = document.querySelector('.page-header__title, .hero__heading');
    return {
      preset: document.documentElement.dataset.themePreset,
      link: root.getPropertyValue('--fu-link').trim(),
      mark: root.getPropertyValue('--fu-mark').trim(),
      paper: body.backgroundColor,
      ink: root.getPropertyValue('--fu-ink').trim(),
      headingColor: header ? getComputedStyle(header).color : null,
      headingFont: header ? getComputedStyle(header).fontFamily.split(',')[0] : null,
    };
  });
}

async function sliderMetrics() {
  return page.evaluate(() => {
    const slider = document.querySelector('[data-testid="home-slider"]');
    if (!slider) return null;
    const slides = [...slider.querySelectorAll('[data-testid="home-slide"]')];
    const frame = slider.querySelector('.home-slider__frame');
    const tops = slides.map((slide) => {
      const media = slide.querySelector('.home-slider__media');
      const copy = slide.querySelector('.home-slider__copy');
      const slideBox = slide.getBoundingClientRect();
      const mediaBox = media ? media.getBoundingClientRect() : null;
      return {
        slideTop: Math.round(slideBox.top),
        slideHeight: Math.round(slideBox.height),
        mediaTopOffset: mediaBox ? Math.round(mediaBox.top - slideBox.top) : null,
        mediaHeight: mediaBox ? Math.round(mediaBox.height) : null,
        copyHeight: copy ? Math.round(copy.getBoundingClientRect().height) : null,
      };
    });
    return {
      variant: slider.dataset.variant,
      perView: Number(slider.dataset.perView),
      slides: slides.length,
      dots: slider.querySelectorAll('.home-slider__dot').length,
      arrows: slider.querySelectorAll('.home-slider__arrow button').length,
      ctas: slider.querySelectorAll('.home-slider__cta-arrow').length,
      frameWidth: frame ? Math.round(frame.getBoundingClientRect().width) : null,
      slideWidth: slides[0] ? Math.round(slides[0].getBoundingClientRect().width) : null,
      tops,
    };
  });
}

const record = (entry) => {
  captures.push(entry);
  console.log(JSON.stringify(entry));
};

try {
  // ── 1. Theme presets on the home page and the events index ────────────────
  for (const theme of THEMES) {
    setState({ theme });
    await wait(CACHE_WAIT);

    await open('/?lang=en');
    const homeTokens = await themeTokens();
    await page.locator('.hero, .home-slider').first().scrollIntoViewIfNeeded();
    await page.waitForTimeout(500);
    await page.screenshot({ path: path.join(SHOTS, `theme-${theme}-home.png`), fullPage: true });

    await open('/events/');
    const eventTokens = await themeTokens();
    await page.waitForTimeout(400);
    await page.screenshot({ path: path.join(SHOTS, `theme-${theme}-events.png`), fullPage: true });

    record({ kind: 'theme', theme, home: homeTokens, events: eventTokens });
  }

  setState({ theme: original.theme || 'clinical' });
  await wait(CACHE_WAIT);

  // ── 2. Slider variant × per-view ─────────────────────────────────────────
  for (const variant of VARIANTS) {
    for (const perView of PER_VIEWS) {
      setState({ variant, per_view: perView });
      await wait(CACHE_WAIT);
      await open('/?lang=en');
      const metrics = await sliderMetrics();
      const slider = page.locator('[data-testid="home-slider"]');
      if (await slider.count()) {
        await slider.scrollIntoViewIfNeeded();
        await page.waitForTimeout(400);
        await slider.screenshot({ path: path.join(SHOTS, `slider-${variant}-${perView}.png`) });
      }
      const offsets = metrics?.tops.map((t) => t.mediaTopOffset) ?? [];
      record({
        kind: 'slider',
        variant,
        // What the CMS asked for vs what the slider could render: with fewer
        // slides than the requested per-view the slider clamps, so the capture
        // is labelled with both numbers instead of pretending to be 3-up.
        requestedPerView: perView,
        clamped: Boolean(metrics && metrics.perView !== perView),
        ...metrics,
        mediaTopsAligned: new Set(offsets).size === 1,
        slideHeightsEqual: new Set((metrics?.tops ?? []).map((t) => t.slideHeight)).size === 1,
      });
    }
  }
} finally {
  setState({
    variant: original.variant || 'editorial',
    per_view: original.per_view || 1,
    theme: original.theme || 'clinical',
  });
  await browser.close();
}

const escapeHtml = (value) => String(value)
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const themeCards = captures.filter((c) => c.kind === 'theme').map((c) => `<article class="card">
  <h3>${escapeHtml(c.theme)}</h3>
  <p class="meta">preset on &lt;html&gt;: home ${escapeHtml(c.home.preset)} · events ${escapeHtml(c.events.preset)}</p>
  <p class="tokens">--fu-link home ${escapeHtml(c.home.link)} / events ${escapeHtml(c.events.link)}<br>
     --fu-mark ${escapeHtml(c.home.mark)} · paper ${escapeHtml(c.home.paper)} · ink ${escapeHtml(c.home.ink)}</p>
  <a href="shots/theme-${escapeHtml(c.theme)}-home.png"><img src="shots/theme-${escapeHtml(c.theme)}-home.png" alt="home ${escapeHtml(c.theme)}"></a>
  <a href="shots/theme-${escapeHtml(c.theme)}-events.png"><img src="shots/theme-${escapeHtml(c.theme)}-events.png" alt="events ${escapeHtml(c.theme)}"></a>
</article>`).join('\n');

const sliderCards = captures.filter((c) => c.kind === 'slider').map((c) => {
  const bad = !c.mediaTopsAligned || !c.slideHeightsEqual;
  return `<article class="card ${bad ? 'bad' : ''}">
  <h3>${escapeHtml(c.variant)} · ${c.clamped ? `${c.requestedPerView}-up requested → ${c.perView}-up rendered` : `${c.perView}-up`}</h3>
  <p class="meta">slides ${c.slides} · dots ${c.dots} · arrows ${c.arrows} · ctas ${c.ctas} · slide ${c.slideWidth}/${c.frameWidth}px${c.clamped ? ` · <b>clamped: only ${c.slides} slides in the CMS</b>` : ''}</p>
  <p class="tokens">media tops ${escapeHtml(JSON.stringify(c.tops.map((t) => t.mediaTopOffset)))} · heights ${escapeHtml(JSON.stringify(c.tops.map((t) => t.slideHeight)))}${bad ? ' · <b>misaligned</b>' : ' · aligned'}</p>
  <a href="shots/slider-${escapeHtml(c.variant)}-${c.perView}.png"><img src="shots/slider-${escapeHtml(c.variant)}-${c.perView}.png" alt="${escapeHtml(c.variant)} ${c.perView}"></a>
</article>`;
}).join('\n');

writeFileSync(path.join(OUT_DIR, 'report.json'), JSON.stringify({ original, captures }, null, 2));
writeFileSync(path.join(OUT_DIR, 'index.html'), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Evidara — theme &amp; slider matrix</title>
<style>
  body { font-family: ui-sans-serif, system-ui, sans-serif; background: #f4f5f2; color: #14161a; margin: 0; padding: 2rem; }
  h1 { font-size: 1.5rem; margin: 0 0 .3rem; }
  h2 { font-size: 1.05rem; margin: 2rem 0 .75rem; text-transform: uppercase; letter-spacing: .08em; }
  .lede { color: #59606b; font-size: .85rem; margin: 0 0 .5rem; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 1.25rem; }
  .card { background: #fff; border: 2px solid #14161a; padding: .8rem; }
  .card.bad { border-color: #c01818; }
  .card h3 { margin: 0 0 .25rem; font-size: .95rem; text-transform: capitalize; }
  .meta, .tokens { font: .7rem/1.5 ui-monospace, monospace; color: #59606b; margin: 0 0 .5rem; }
  .tokens b { color: #c01818; }
  img { width: 100%; border: 1px solid #d8dbd4; margin-top: .5rem; background: #fff; }
</style></head>
<body>
<h1>Evidara — theme preset &amp; slider matrix</h1>
<p class="lede">${new Date().toISOString()} · ${escapeHtml(FRONTEND)} · originals restored after capture (${escapeHtml(JSON.stringify(original))})</p>
<h2>Theme presets (home + events)</h2>
<div class="grid">${themeCards}</div>
<h2>Slider variant × per-view</h2>
<div class="grid">${sliderCards}</div>
</body></html>`);

console.log(`gallery: file://${path.join(OUT_DIR, 'index.html')}`);
