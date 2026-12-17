/**
 * Operit Custom Platform Research — full-page preview + asset audit.
 *
 * Captures every public route at desktop and mobile width, records each asset
 * the page requests (document, stylesheet, script, font, image) and flags any
 * that did not answer 2xx/3xx, any <img> that decoded to zero pixels, any font
 * face the browser failed to load, and console/page errors. Writes a gallery
 * HTML next to the screenshots so the result can be reviewed as one page.
 *
 * Usage:
 *   node preview-pages.mjs                 # http://127.0.0.1:3003
 *   node preview-pages.mjs http://host:port out/
 *
 * Requires a running frontend dev/preview server and, for CMS-backed content,
 * the Django API the Astro server proxies to.
 */
import { chromium } from '@playwright/test';
import { mkdirSync, writeFileSync } from 'node:fs';
import path from 'node:path';

const BASE_URL = (process.argv[2] || 'http://127.0.0.1:3003').replace(/\/$/, '');
const OUT_DIR = path.resolve(process.argv[3] || '/tmp/operit-custom-platform-pages');
const SHOTS = path.join(OUT_DIR, 'shots');
mkdirSync(SHOTS, { recursive: true });

const PAGES = [
  { name: 'home', url: '/' },
  { name: 'events', url: '/events/' },
  { name: 'courses', url: '/courses/' },
  { name: 'about', url: '/about/' },
  { name: 'about-research', url: '/about/research/' },
  { name: 'about-education', url: '/about/education/' },
  { name: 'about-founder', url: '/about/founder/' },
  { name: 'services', url: '/services/' },
  { name: 'features', url: '/features/' },
  { name: 'pricing', url: '/pricing/' },
  { name: 'products', url: '/products/' },
  { name: 'research', url: '/research/' },
  { name: 'research-apply', url: '/research/apply/' },
  { name: 'team', url: '/team/' },
  { name: 'blog', url: '/blog/' },
  { name: 'contact', url: '/contact/' },
  { name: 'faq', url: '/faq/' },
  { name: 'documents', url: '/documents/' },
  { name: 'privacy', url: '/privacy/' },
];

const VIEWPORTS = [
  { label: 'desktop', width: 1440, height: 900 },
  { label: 'mobile', width: 390, height: 844 },
];

const isAsset = (url) => /\.(css|js|mjs|woff2?|ttf|otf|svg|png|jpe?g|webp|avif|gif|ico)(\?|$)/i.test(url);

async function scrollThrough(page) {
  // Reveal-on-scroll animations gate content on IntersectionObserver; walk the
  // document so the screenshot shows what a reader would actually reach.
  await page.evaluate(async () => {
    const step = Math.round(window.innerHeight * 0.8);
    for (let y = 0; y <= document.body.scrollHeight; y += step) {
      window.scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 60));
    }
    window.scrollTo(0, document.body.scrollHeight);
    await new Promise((r) => setTimeout(r, 250));
    window.scrollTo(0, 0);
  });
  await page.waitForTimeout(400);
}

async function audit(page) {
  return page.evaluate(() => {
    const brokenImages = [...document.querySelectorAll('img')]
      .filter((img) => img.complete && img.naturalWidth === 0)
      .map((img) => img.getAttribute('src') || '(inline)');

    // Fonts actually used by the page, and whether each resolved to a real face.
    const fontChecks = [];
    for (const face of document.fonts) {
      fontChecks.push({ family: face.family, weight: face.weight, status: face.status });
    }

    const emptySections = [...document.querySelectorAll('main section, main > section')]
      .filter((section) => section.getBoundingClientRect().height > 40 && section.innerText.trim().length < 40)
      .map((section) => section.className || section.id || '(unnamed)')
      .slice(0, 6);

    const stylesheets = [...document.styleSheets].filter((sheet) => {
      try {
        return !sheet.cssRules.length;
      } catch {
        return false;
      }
    }).length;

    return {
      title: document.title,
      theme: document.documentElement.dataset.themePreset || null,
      lang: document.documentElement.lang,
      brokenImages,
      failedFonts: fontChecks.filter((f) => f.status === 'error'),
      fontFaces: fontChecks.length,
      emptySections,
      emptyStylesheets: stylesheets,
      height: document.body.scrollHeight,
    };
  });
}

const results = [];
const browser = await chromium.launch({ headless: true });

try {
  for (const viewport of VIEWPORTS) {
    const context = await browser.newContext({ viewport });
    await context.addInitScript(() => {
      localStorage.setItem('ctc_consent', 'declined');
      localStorage.setItem('theme', 'light');
    });
    const page = await context.newPage();

    for (const item of PAGES) {
      const log = {
        ...viewport,
        name: item.name,
        url: item.url,
        http: 0,
        assets: {},
        bad: [],
        consoleErrors: [],
        pageErrors: [],
        page: null,
      };
      page.on('console', (msg) => {
        if (msg.type() === 'error') log.consoleErrors.push(msg.text().slice(0, 260));
      });
      page.on('pageerror', (err) => log.pageErrors.push(String(err).slice(0, 260)));
      page.on('response', (response) => {
        const url = response.url();
        if (!isAsset(url)) return;
        const kind = url.match(/\.(css)(\?|$)/i) ? 'css'
          : url.match(/\.(m?js)(\?|$)/i) ? 'js'
            : url.match(/\.(woff2?|ttf|otf)(\?|$)/i) ? 'font'
              : 'image';
        log.assets[kind] = (log.assets[kind] || 0) + 1;
        if (response.status() >= 400) {
          log.bad.push({ kind, status: response.status(), url: url.replace(BASE_URL, '').slice(0, 140) });
        }
      });
      page.on('requestfailed', (request) => {
        if (!isAsset(request.url())) return;
        log.bad.push({
          kind: 'failed',
          status: 0,
          url: request.url().replace(BASE_URL, '').slice(0, 140),
          reason: request.failure()?.errorText || '',
        });
      });

      try {
        const response = await page.goto(BASE_URL + item.url, { waitUntil: 'networkidle', timeout: 45_000 });
        log.http = response?.status() ?? 0;
        await page.waitForTimeout(700);
        await scrollThrough(page);
        log.page = await audit(page);
        await page.screenshot({
          path: path.join(SHOTS, `${item.name}-${viewport.label}.png`),
          fullPage: true,
        });
      } catch (error) {
        log.pageErrors.push(`NAVIGATION: ${String(error).slice(0, 200)}`);
      }

      // Listeners are per-page; detach the counters by rebuilding the page for
      // the next route so one route's failures never bleed into the next.
      await page.removeAllListeners();
      results.push(log);
      const issues = log.bad.length + log.consoleErrors.length + log.pageErrors.length
        + (log.page?.brokenImages.length || 0);
      console.log(`${issues ? '⚠' : '✓'} ${viewport.label} ${item.name} http=${log.http} assets=${JSON.stringify(log.assets)} issues=${issues}`);
    }

    await context.close();
  }
} finally {
  await browser.close();
}

// ── Report ──────────────────────────────────────────────────────────────────
const escapeHtml = (value) => String(value)
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const rows = results.map((r) => {
  const issues = [
    ...r.bad.map((b) => `${b.kind} ${b.status || b.reason} → ${b.url}`),
    ...(r.page?.brokenImages || []).map((src) => `broken image → ${src}`),
    ...r.consoleErrors.map((e) => `console → ${e}`),
    ...r.pageErrors.map((e) => `page → ${e}`),
  ];
  const shot = `shots/${r.name}-${r.label}.png`;
  return { ...r, issues, shot };
});

writeFileSync(path.join(OUT_DIR, 'report.json'), JSON.stringify(rows, null, 2));

const totals = rows.reduce((acc, r) => {
  acc.pages += 1;
  acc.issues += r.issues.length;
  for (const [kind, count] of Object.entries(r.assets)) acc.assets[kind] = (acc.assets[kind] || 0) + count;
  return acc;
}, { pages: 0, issues: 0, assets: {} });

const cards = rows.map((r) => `<article class="card ${r.issues.length ? 'bad' : 'ok'}">
  <h3>${escapeHtml(r.name)} <span class="meta">${r.label} · ${r.http}</span></h3>
  <p class="url">${escapeHtml(r.url)} · theme ${escapeHtml(r.page?.theme || '—')} · ${r.page?.height || 0}px</p>
  <a href="${r.shot}"><img src="${r.shot}" alt="${escapeHtml(r.name)} ${r.label}" loading="lazy"></a>
  <p class="assets">${Object.entries(r.assets).map(([k, v]) => `${k} ${v}`).join(' · ') || 'no assets'}</p>
  ${r.issues.length
    ? `<details open><summary>${r.issues.length} issue(s)</summary><ul>${r.issues.map((i) => `<li>${escapeHtml(i)}</li>`).join('')}</ul></details>`
    : '<p class="clean">No failed assets, broken images or console errors.</p>'}
</article>`).join('\n');

writeFileSync(path.join(OUT_DIR, 'index.html'), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Operit Custom Platform Research — page preview</title>
<style>
  body { font-family: ui-sans-serif, system-ui, sans-serif; background: #f4f5f2; color: #14161a; margin: 0; padding: 2rem; }
  h1 { font-size: 1.5rem; margin: 0 0 .25rem; }
  .lede { color: #59606b; margin: 0 0 .35rem; font-size: .9rem; }
  .totals { font: 600 .8rem/1.5 ui-monospace, monospace; background: #fff; border: 2px solid #14161a; padding: .75rem 1rem; display: inline-block; margin: 1rem 0 1.75rem; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(420px, 1fr)); gap: 1.25rem; }
  .card { background: #fff; border: 2px solid #14161a; padding: .9rem; }
  .card.bad { border-color: #c01818; }
  .card h3 { font-size: .95rem; margin: 0 0 .2rem; display: flex; justify-content: space-between; gap: .5rem; }
  .meta { font: 500 .7rem/1.6 ui-monospace, monospace; color: #59606b; }
  .url { font: .72rem/1.5 ui-monospace, monospace; color: #59606b; margin: 0 0 .6rem; }
  img { width: 100%; border: 1px solid #d8dbd4; background: #fff; }
  .assets { font: .68rem/1.5 ui-monospace, monospace; color: #59606b; margin: .5rem 0 0; }
  details { font-size: .76rem; margin-top: .5rem; }
  summary { cursor: pointer; font-weight: 700; color: #c01818; }
  ul { margin: .4rem 0 0; padding-left: 1.1rem; }
  li { margin: .15rem 0; word-break: break-word; }
  .clean { font-size: .74rem; color: #19713a; margin: .5rem 0 0; }
</style></head>
<body>
<h1>Operit Custom Platform Research — page preview</h1>
<p class="lede">${new Date().toISOString()} · ${escapeHtml(BASE_URL)} · ${VIEWPORTS.length} viewports, full page, reveals triggered</p>
<div class="totals">${totals.pages} captures · ${totals.issues} issue(s) · ${Object.entries(totals.assets).map(([k, v]) => `${k} ${v}`).join(' · ')}</div>
<div class="grid">${cards}</div>
</body></html>`);

console.log(`\n${totals.pages} captures, ${totals.issues} issue(s)`);
console.log(`assets: ${JSON.stringify(totals.assets)}`);
console.log(`gallery: file://${path.join(OUT_DIR, 'index.html')}`);
