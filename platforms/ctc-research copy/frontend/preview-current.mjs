import { chromium } from '@playwright/test';
const base = 'http://127.0.0.1:3003';
const out = process.argv[2] || '/tmp/operit-custom-platform-preview';
const browser = await chromium.launch();
const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
await context.addInitScript(() => localStorage.setItem('ctc_consent', 'declined'));
const page = await context.newPage();
const errors = [];
page.on('console', (msg) => { if (msg.type() === 'error') errors.push(msg.text()); });
page.on('pageerror', (error) => errors.push(`pageerror: ${error.message}`));
await page.goto(`${base}/?lang=en`, { waitUntil: 'networkidle' });
await page.waitForTimeout(500);
const slider = page.locator('[data-testid="home-slider"]');
console.log(JSON.stringify({
  variant: await slider.getAttribute('data-variant'),
  perView: await slider.getAttribute('data-per-view'),
  slides: await page.locator('[data-testid="home-slide"]').count(),
  dots: await page.locator('.home-slider__dot').count(),
  arrows: await page.locator('.home-slider__arrow button').count(),
  progress: await page.locator('.home-slider__progress').count(),
  ctas: await page.locator('.home-slider__cta-arrow').count(),
  theme: await page.locator('html').getAttribute('data-theme-preset'),
  errors,
}));
await page.screenshot({ path: `${out}-home.png`, fullPage: true });
if (await slider.count()) await slider.screenshot({ path: `${out}-slider.png` });
await page.setViewportSize({ width: 390, height: 844 });
await page.waitForTimeout(300);
if (await slider.count()) await slider.screenshot({ path: `${out}-mobile.png` });
await browser.close();
