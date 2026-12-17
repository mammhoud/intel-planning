import { chromium } from 'playwright';

async function main(){
  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 820 } });
  const page = await ctx.newPage();
  await page.goto('http://127.0.0.1:3003/', { waitUntil: 'networkidle' });
  await page.waitForTimeout(1200);

  const dir = process.env.SCREENSHOT_DIR || '/tmp/operit-custom-platform-motion';
  await page.waitForFunction(() => !!document.querySelector('[data-testid="home-slider"]'));
  await page.evaluate(() => document.fonts.ready);

  // Header: rest
  await page.evaluate(() => window.scrollTo(0,0));
  await page.waitForTimeout(400);
  await page.locator('header').screenshot({ path: `${dir}/header-rest.png` });

  // Header: scrolled
  await page.evaluate(() => window.scrollTo(0, 600));
  await page.waitForTimeout(500);
  await page.locator('header').screenshot({ path: `${dir}/header-scrolled.png` });

  // Slider: current state with active slide visible
  const slider = page.locator('[data-testid="home-slider"]');
  await slider.scrollIntoViewIfNeeded();
  await page.waitForTimeout(900);
  await slider.screenshot({ path: `${dir}/slider-slide-default.png` });

  // Force motion variants via data attributes for the visual comparison
  await page.evaluate(() => {
    const s = document.querySelector('[data-testid="home-slider"]');
    const h = document.querySelector('header[data-page-variant]');
    if (s) s.setAttribute('data-motion','fade');
    if (h) h.setAttribute('data-header-motion','reveal');
  });
  await page.evaluate(() => window.scrollTo(0,0));
  await page.waitForTimeout(450);
  await page.locator('header').screenshot({ path: `${dir}/header-reveal-rest.png` });
  await page.evaluate(() => window.scrollTo(0, 700));
  await page.waitForTimeout(550);
  await page.locator('header').screenshot({ path: `${dir}/header-reveal-scrolled.png` });

  await slider.scrollIntoViewIfNeeded();
  await page.waitForTimeout(700);
  await slider.screenshot({ path: `${dir}/slider-fade.png` });

  await page.evaluate(() => {
    const s = document.querySelector('[data-testid="home-slider"]');
    if (s) { s.removeAttribute('data-motion'); s.setAttribute('data-motion','rise'); }
  });
  await slider.scrollIntoViewIfNeeded();
  await page.waitForTimeout(900);
  await slider.screenshot({ path: `${dir}/slider-rise.png` });

  await browser.close();
  console.log('screenshots written to', dir);
}
main().catch(e => { console.error(e); process.exit(1); });
