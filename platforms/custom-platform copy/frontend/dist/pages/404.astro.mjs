import { c as createAstro, a as createComponent, r as renderComponent, b as renderTemplate, m as maybeRenderHead } from '../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { c as cachedSiteSettings, a as cachedNavigation, $ as $$Layout } from '../chunks/Layout_D8SAhnx1.mjs';
export { renderers } from '../renderers.mjs';

const $$Astro = createAstro("https://landing.custom-platform");
const $$404 = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$404;
  let siteSettings;
  let navData;
  try {
    [siteSettings, navData] = await Promise.all([cachedSiteSettings(), cachedNavigation(Astro2.url.pathname)]);
  } catch {
  }
  return renderTemplate`${renderComponent($$result, "Layout", $$Layout, { "title": "Page Not Found", "description": "The page you're looking for doesn't exist.", "navItems": navData?.nav_items, "siteSettings": siteSettings }, { "default": async ($$result2) => renderTemplate` ${maybeRenderHead()}<section class="section-hero reg-marks overflow-hidden py-24 md:py-32"> <div class="container-fusion"> <div class="mx-auto max-w-2xl text-center"> <p class="tag-marker mb-6">error</p> <div class="mb-5 font-mono text-7xl font-semibold tracking-tight text-op-link md:text-8xl">404</div> <h1 class="mb-4 font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">Page not found</h1> <p class="mb-10 font-mono text-[0.8rem] uppercase tracking-wider text-op-muted">
GET ${new URL(Astro2.url.pathname, "https://landing.custom-platform").pathname} → 404 Not Found
</p> <div class="flex flex-col justify-center gap-3 sm:flex-row"> <a href="/" class="btn-primary !px-7 !py-3">Back to Home</a> <a href="/contact/" class="btn-secondary !px-7 !py-3">Contact Support</a> </div> </div> </div> </section> ` })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/404.astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/404.astro";
const $$url = "/404";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: $$404,
  file: $$file,
  url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
