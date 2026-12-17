import { c as createAstro, a as createComponent, m as maybeRenderHead, d as addAttribute, b as renderTemplate, r as renderComponent, F as Fragment } from '../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { f as fusionApiUrl, c as cachedSiteSettings, a as cachedNavigation, b as cachedPageData, $ as $$Layout } from '../chunks/Layout_D8SAhnx1.mjs';
import 'clsx';
import { $ as $$ContentError } from '../chunks/ContentError_DpCmldOL.mjs';
import { $ as $$HtmxBootstrap } from '../chunks/HtmxBootstrap_DjKEgiYu.mjs';
export { renderers } from '../renderers.mjs';

const $$Astro$2 = createAstro("https://landing.custom-platform");
const $$AssistantPanelTarget = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$2, $$props, $$slots);
  Astro2.self = $$AssistantPanelTarget;
  const { endpoint, route } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<div class="live-fragment__target assistant-panel__mount"${addAttribute(endpoint, "hx-get")} hx-trigger="load" hx-target="this" hx-swap="innerHTML"${addAttribute(endpoint, "data-fragment-endpoint")}> <!-- Chat-shaped loading skeleton while the backend responds --> <div class="assistant-panel__skeleton flex flex-col gap-3 p-6" aria-hidden="true"> <span class="fusion-skeleton__line self-end rounded-2xl" style="width:45%;height:1.9rem"></span> <span class="fusion-skeleton__line rounded-2xl" style="width:72%;height:1.9rem"></span> <span class="fusion-skeleton__line self-end rounded-2xl" style="width:56%;height:1.9rem"></span> <span class="fusion-skeleton__line rounded-2xl" style="width:64%;height:1.9rem"></span> <p class="mt-4 text-center font-mono text-[0.7rem] uppercase tracking-wider text-op-muted">
requesting ${route} · text/html
</p> </div> <!-- Quiet error fallback (swap listener lives in htmx-bootstrap.ts). --> <template data-fragment-fallback> <p class="assistant-panel__fallback p-6 text-center text-sm text-op-muted">
The assistant is not reachable right now (is the Django server running at
<code class="font-mono">${endpoint}</code>?).
</p> </template><code class="font-mono"></code></div>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/AssistantPanelTarget.astro", void 0);

const $$Astro$1 = createAstro("https://landing.custom-platform");
const $$AssistantPanel = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$1, $$props, $$slots);
  Astro2.self = $$AssistantPanel;
  const { route = "/assistant/panel/", label = "assistant" } = Astro2.props;
  `${fusionApiUrl.replace(/\/+$/, "")}/${route.replace(/^\/+/, "")}`;
  return renderTemplate`${maybeRenderHead()}<section class="assistant-panel doc-sheet bg-op-paper py-16 md:py-20" data-live-fragment> <div class="container-fusion"> <div class="mx-auto max-w-3xl"> <div class="card overflow-hidden"> <!-- Panel header --> <header class="assistant-panel__header flex flex-wrap items-center justify-between gap-3 border-b border-op-line px-6 py-4"> <div class="flex items-center gap-3"> <p class="tag-marker">${label}</p> <span class="status-line"> <span class="dot" aria-hidden="true"></span> online
</span> </div> <span class="font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-muted">
htmx · sse
</span> </header> ${renderTemplate`<div class="assistant-panel__offline p-10 text-center"> <p class="mb-2 font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-muted">offline</p> <p class="text-sm text-op-muted">
The assistant needs the Django backend. Rebuild the frontend with
<code class="font-mono">PUBLIC_ENABLE_BACKEND=true</code> to enable it.
</p> </div>`} </div> </div> </div> </section>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/blocks/AssistantPanel.astro", void 0);

const $$Astro = createAstro("https://landing.custom-platform");
const $$Assistant = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$Assistant;
  let siteSettings;
  let navData;
  let pageData;
  try {
    [siteSettings, navData, pageData] = await Promise.all([
      cachedSiteSettings(),
      cachedNavigation(Astro2.url.pathname),
      cachedPageData("assistant")
    ]);
  } catch {
  }
  const pageHero = pageData?.hero;
  return renderTemplate`${renderComponent($$result, "Layout", $$Layout, { "title": pageData?.title, "description": pageData?.search_description, "navItems": navData?.nav_items, "siteSettings": siteSettings, "pageSlug": "assistant" }, { "default": async ($$result2) => renderTemplate`${pageData ? renderTemplate`${renderComponent($$result2, "Fragment", Fragment, {}, { "default": async ($$result3) => renderTemplate` ${maybeRenderHead()}<section class="section-hero reg-marks overflow-hidden py-16"> <div class="container-fusion"> <div class="mx-auto max-w-2xl text-center"> ${pageHero?.badge && renderTemplate`<p class="tag-marker mb-5">${pageHero.badge}</p>`} <h1 class="mb-4 font-display text-4xl font-bold tracking-tight md:text-5xl"> ${pageHero?.title} </h1> ${pageHero?.subtitle && renderTemplate`<p class="text-lg text-op-muted">${pageHero.subtitle}</p>`} </div> </div> </section> ${renderComponent($$result3, "AssistantPanel", $$AssistantPanel, {})} ` })}` : renderTemplate`<section class="py-32"><div class="container">${renderComponent($$result2, "ContentError", $$ContentError, { "label": "Assistant unavailable", "showHomeLink": true })}</div></section>`}${renderComponent($$result2, "HtmxBootstrap", $$HtmxBootstrap, {})} ` })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/assistant.astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/assistant.astro";
const $$url = "/assistant";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: $$Assistant,
  file: $$file,
  url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
