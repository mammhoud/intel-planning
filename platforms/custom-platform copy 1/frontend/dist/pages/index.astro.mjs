import { c as createAstro, a as createComponent, m as maybeRenderHead, r as renderComponent, d as addAttribute, b as renderTemplate, F as Fragment, u as unescapeHTML, e as renderScript } from '../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { c as cachedSiteSettings, a as cachedNavigation, b as cachedPageData, s as sectionHead, $ as $$Layout } from '../chunks/Layout_D8SAhnx1.mjs';
import { a as $$Skeleton, $ as $$Hero } from '../chunks/Hero_r0MTxr8h.mjs';
import 'clsx';
import { $ as $$CTA } from '../chunks/CTA_BHvmxtxc.mjs';
import { $ as $$Toast } from '../chunks/Toast_Bt0iIehT.mjs';
import { $ as $$HtmxBootstrap } from '../chunks/HtmxBootstrap_DjKEgiYu.mjs';
export { renderers } from '../renderers.mjs';

const $$Astro$3 = createAstro("https://landing.custom-platform");
const $$Stats = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$3, $$props, $$slots);
  Astro2.self = $$Stats;
  const defaultStats = [
    { label: "Total page weight", value: 30, suffix: "KB" },
    { label: "Client-side framework", value: 0, suffix: "KB" },
    { label: "Time to first byte", value: "<0.1", suffix: "s" },
    { label: "HTML, not JSON", value: 100, suffix: "%" }
  ];
  const { stats = defaultStats } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<section class="stats"> <div class="container-fusion"> <div class="relative"> <div data-hydrate-skeleton> ${renderComponent($$result, "Skeleton", $$Skeleton, { "variant": "stats-row", "count": stats.length })} </div> <div data-hydrate-content class="stats__grid"> ${stats.map((stat) => renderTemplate`<div class="stats__item" x-data="{ shown: false, count: 0 }" x-intersect.once="shown = true"> <p class="stats__label"> ${stat.label} </p> <div class="stats__value"${addAttribute(
    typeof stat.value === "number" ? `shown ? count.toLocaleString() + '${stat.suffix ?? ""}' : '0${stat.suffix ?? ""}'` : `'${stat.value}' + '${stat.suffix ?? ""}'`,
    "x-text"
  )}${addAttribute(
    typeof stat.value === "number" ? `if (shown && count === 0) { const target = ${stat.value}; const step = Math.max(1, Math.ceil(target / 30)); const t = setInterval(() => { count += step; if (count >= target) { count = target; clearInterval(t); } }, 30); }` : void 0,
    "x-effect"
  )}> ${typeof stat.value === "number" ? `0${stat.suffix ?? ""}` : `${stat.value}${stat.suffix ?? ""}`} </div> </div>`)} </div> </div> </div> </section>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/blocks/Stats.astro", void 0);

const $$Astro$2 = createAstro("https://landing.custom-platform");
const $$OutcomeFramework = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$2, $$props, $$slots);
  Astro2.self = $$OutcomeFramework;
  const {
    eyebrow,
    heading,
    intro,
    metrics,
    problems,
    switchEyebrow,
    switchTitle,
    switchIntro,
    switchCtaLabel,
    switchCtaHref,
    outcomes,
    benefitsEyebrow,
    benefitsTitle,
    deliveryEyebrow,
    deliveryTitle,
    steps,
    journeyEyebrow,
    journeyTitle,
    journeyIntro,
    journeyNodes,
    journeyCaption,
    roiEyebrow,
    roiTitle,
    roiIntro,
    roiPeopleLabel,
    roiHoursLabel,
    roiRateLabel,
    roiOutputLabel,
    roiNote,
    faqs,
    bandEyebrow,
    bandTitle,
    bandIntro,
    bandCtaLabel,
    bandCtaHref
  } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<section id="outcomes" class="doc-sheet bg-op-card py-20 md:py-28" aria-labelledby="outcomes-heading"> <div class="container-fusion"> <div class="mx-auto max-w-3xl text-center"> <p class="tag-marker mb-4">${eyebrow}</p> <h2 id="outcomes-heading" class="font-display text-3xl font-bold tracking-tight text-op-ink md:text-5xl">${heading}</h2> <p class="mx-auto mt-5 max-w-2xl text-base leading-relaxed text-op-muted md:text-lg">${intro}</p> </div> <div class="mt-12 grid gap-px overflow-hidden rounded-xl border border-op-line bg-op-line sm:grid-cols-2 lg:grid-cols-4" aria-label="Engineering signals"> ${metrics.map((metric, index) => renderTemplate`<div class="bg-op-card p-6"${addAttribute(index, "data-outcome-metric")}> <p class="font-mono text-3xl font-semibold tracking-tight text-op-link md:text-4xl">${metric.value}</p> <p class="mt-3 font-display text-base font-semibold text-op-ink">${metric.label}</p> <p class="mt-1 text-sm leading-relaxed text-op-muted">${metric.detail}</p> </div>`)} </div> <div class="mt-20 grid gap-10 lg:grid-cols-[0.8fr_1.2fr] lg:items-start"> <div class="lg:sticky lg:top-28"> <p class="tag-marker mb-4">${switchEyebrow}</p> <h3 class="font-display text-2xl font-bold tracking-tight text-op-ink md:text-3xl">${switchTitle}</h3> <p class="mt-4 text-sm leading-relaxed text-op-muted">${switchIntro}</p> <a${addAttribute(switchCtaHref, "href")} class="btn-secondary mt-7 inline-flex">${switchCtaLabel} <span aria-hidden="true">→</span></a> </div> <ul class="grid gap-3" aria-label="Common engineering constraints"> ${problems.map((problem, index) => renderTemplate`<li class="card flex items-start gap-4 p-5 md:p-6"> <span class="font-mono text-xs text-op-link">0${index + 1}</span> <span class="text-sm leading-relaxed text-op-ink md:text-base">${problem}</span> </li>`)} </ul> </div> <div class="mt-24" aria-labelledby="delivery-heading"> <div class="mb-8 max-w-2xl"> <p class="tag-marker mb-4">${deliveryEyebrow}</p> <h3 id="delivery-heading" class="font-display text-2xl font-bold tracking-tight text-op-ink md:text-3xl">${deliveryTitle}</h3> </div> <ol class="grid gap-3 md:grid-cols-5"> ${steps.map((step, index) => renderTemplate`<li class="relative border border-op-line bg-op-paper p-5 md:min-h-36"> <span class="font-mono text-xs text-op-link">0${index + 1}</span> <h4 class="mt-8 font-display text-lg font-semibold text-op-ink">${step}</h4> ${index < 4 && renderTemplate`<span class="absolute right-4 top-1/2 hidden -translate-y-1/2 text-op-link md:block" aria-hidden="true"> <svg class="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.4"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5l7 7-7 7"></path></svg> </span>`} </li>`)} </ol> </div> <div class="mt-24" aria-labelledby="services-heading"> <div class="mb-8 max-w-2xl"> <p class="tag-marker mb-4">${benefitsEyebrow}</p> <h3 id="services-heading" class="font-display text-2xl font-bold tracking-tight text-op-ink md:text-3xl">${benefitsTitle}</h3> </div> <div class="grid gap-5 lg:grid-cols-3"> ${outcomes.map((item, index) => renderTemplate`<article class="card flex flex-col p-6 md:p-7"${addAttribute(index, "data-outcome-service")}> <span class="font-mono text-xs text-op-link">0${index + 1} · ${item.title}</span> <div class="mt-7 space-y-4 text-sm leading-relaxed"> <p><strong class="text-op-ink">Problem.</strong> <span class="text-op-muted">${item.problem}</span></p> <p><strong class="text-op-ink">Approach.</strong> <span class="text-op-muted">${item.solution}</span></p> <p class="border-t border-op-line pt-4"><strong class="text-op-link">Outcome.</strong> <span class="text-op-ink">${item.outcome}</span></p> </div> </article>`)} </div> </div> <div class="mt-24 grid gap-8 lg:grid-cols-[1.1fr_0.9fr] lg:items-center"> <div> <p class="tag-marker mb-4">${journeyEyebrow}</p> <h3 class="font-display text-2xl font-bold tracking-tight text-op-ink md:text-3xl">${journeyTitle}</h3> <p class="mt-4 max-w-xl text-sm leading-relaxed text-op-muted">${journeyIntro}</p> </div> <div class="rounded-xl border border-op-line bg-op-ink p-5 text-op-paper md:p-6" aria-label="Customer journey"> <div class="grid grid-cols-2 gap-2 text-center font-mono text-[0.65rem] uppercase tracking-[0.12em] sm:grid-cols-4"> ${journeyNodes.map((node, index) => renderTemplate`<div class="flex items-center gap-2"> <span class="flex-1 rounded-md border border-op-paper/20 px-2 py-3 text-op-paper/90">${node}</span> ${index < journeyNodes.length - 1 && renderTemplate`<span class="hidden text-op-mark sm:block" aria-hidden="true"> <svg class="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.4"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5l7 7-7 7"></path></svg> </span>`} </div>`)} </div> <p class="mt-5 border-t border-op-paper/15 pt-4 text-center text-xs leading-relaxed text-op-paper/65">${journeyCaption}</p> </div> </div> <div class="mt-24 grid gap-8 lg:grid-cols-[0.9fr_1.1fr] lg:items-start" x-data="{ engineers: 8, hours: 4, rate: 85, get annual() { return Math.round(this.engineers * this.hours * this.rate * 52); } }"> <div> <p class="tag-marker mb-4">${roiEyebrow}</p> <h3 class="font-display text-2xl font-bold tracking-tight text-op-ink md:text-3xl">${roiTitle}</h3> <p class="mt-4 text-sm leading-relaxed text-op-muted">${roiIntro}</p> </div> <div class="card p-6 md:p-8" data-roi-model> <div class="grid gap-5 sm:grid-cols-3"> <label class="text-sm text-op-muted">${roiPeopleLabel}<input class="input-field mt-2" type="number" min="1" max="500" x-model.number="engineers"></label> <label class="text-sm text-op-muted">${roiHoursLabel}<input class="input-field mt-2" type="number" min="1" max="80" x-model.number="hours"></label> <label class="text-sm text-op-muted">${roiRateLabel}<input class="input-field mt-2" type="number" min="1" max="1000" x-model.number="rate"></label> </div> <div class="mt-7 border-t border-op-line pt-6"> <p class="font-mono text-xs uppercase tracking-[0.14em] text-op-muted">${roiOutputLabel}</p> <p class="mt-2 font-display text-4xl font-bold text-op-link" data-roi-output x-text="\`$\${annual.toLocaleString()}\`"></p> <p class="mt-2 text-xs text-op-muted">${roiNote}</p> </div> </div> </div> <div class="mt-24 grid gap-3 md:grid-cols-2" aria-label="Common questions"> ${faqs.map((item) => {
    const question = String(item.question || "");
    const answer = String(item.answer || "");
    return renderTemplate`<details class="group rounded-lg border border-op-line bg-op-card p-5"> <summary class="flex cursor-pointer list-none items-center justify-between gap-4 font-display font-semibold text-op-ink">${question}<span class="text-op-link transition-transform group-open:rotate-45" aria-hidden="true">+</span></summary> <p class="mt-4 max-w-xl text-sm leading-relaxed text-op-muted">${answer}</p> </details>`;
  })} </div> <div class="mt-16 flex flex-col items-start justify-between gap-5 rounded-xl border border-op-link/30 bg-op-link/5 p-6 md:flex-row md:items-center md:p-8"><div><p class="tag-marker mb-2">${bandEyebrow}</p><h3 class="font-display text-xl font-semibold text-op-ink">${bandTitle}</h3><p class="mt-2 text-sm text-op-muted">${bandIntro}</p></div><a${addAttribute(bandCtaHref, "href")} data-assessment-cta class="btn-primary shrink-0">${bandCtaLabel} <span aria-hidden="true">→</span></a> </div> </div> </section>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/blocks/OutcomeFramework.astro", void 0);

const ENTITIES = {
  "&": "&amp;",
  "<": "&lt;",
  ">": "&gt;",
  '"': "&quot;",
  "'": "&#39;"
};
function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ENTITIES[c] ?? c);
}
const LOGO_BRAND = {
  spark: "signalroom",
  ascent: "runbook",
  isometric: "seatmap",
  research: "debrief",
  crest: "structa"
};
const LOGO_SVGS = {
  spark: '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 4v24M26 4v24" stroke-linecap="round"/><path d="M16 7.5l2.6 6.4 6.4 2.6-6.4 2.6L16 25.5l-2.6-6.4L7 16.5l6.4-2.6L16 7.5z" stroke-linejoin="round"/><path d="M11.4 20.6l-2.2 5M20.6 20.6l2.2 5" stroke-linecap="round"/></svg>',
  ascent: '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 26h7v-7h7v-7h7" stroke-linecap="round" stroke-linejoin="round"/><path d="M24.8 12.2l2.4 2.4 4-4.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 6v20" stroke-linecap="round"/></svg>',
  isometric: '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M16 3l11 6v14L16 29 5 23V9l11-6z" stroke-linejoin="round"/><path d="M5 9l11 6 11-6M16 15v14" stroke-linejoin="round"/><path d="M16 10.5l5.8 3.2v6.6L16 23.5l-5.8-3.2v-6.6l5.8-3.2z" stroke-linejoin="round"/><path d="M10.2 13.7l5.8 3.2 5.8-3.2M16 16.9v6.6" stroke-linejoin="round"/></svg>',
  research: '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="16" cy="16" r="9"/><path d="M16 7v18M7 16h18" stroke-linecap="round"/><circle cx="16" cy="16" r="2.5" fill="currentColor" stroke="none"/></svg>',
  crest: '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M16 2.5l11.5 4v9.5c0 6.8-4.9 11.6-11.5 13.5C9.4 27.6 4.5 22.8 4.5 16.5V6.5L16 2.5z" stroke-linejoin="round"/><path d="M9.5 19.5h13" stroke-linecap="round"/><path d="M11.8 14.8l2.9 2.9 5.8-6.3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
};
function brandForStyle(style) {
  return LOGO_BRAND[String(style || "")] ?? "structa";
}
function productLogoMarkup(product) {
  const style = String(product.logo_style || "spark");
  const svg = LOGO_SVGS[style] ?? LOGO_SVGS.crest;
  return `<span class="product-logo" data-brand="${brandForStyle(style)}">${svg}</span>`;
}
const REVEAL = `x-data x-intersect="$el.classList.add('reveal-visible')"`;
function productCardMarkup(product, index) {
  const href = esc(product.href) || `/products/${esc(product.slug || "")}/`;
  const external = String(product.href || "").startsWith("http");
  const externalAttrs = external ? ' target="_blank" rel="noopener noreferrer"' : "";
  const status = product.status === "development" ? '<span class="badge-dev">under development</span>' : "";
  const version = product.version ? `<p class="font-mono text-[0.62rem] uppercase tracking-[0.14em] text-op-muted">${esc(product.version)}</p>` : "";
  const tagline = product.tagline ? `<p class="text-sm leading-relaxed text-op-muted">${esc(product.tagline)}</p>` : "";
  const description = !product.tagline && product.description ? `<p class="text-sm leading-relaxed text-op-muted">${esc(product.description)}</p>` : "";
  const editions = Array.isArray(product.editions) && product.editions.length ? `<div class="flex flex-wrap gap-1.5">${product.editions.slice(0, 3).map((ed) => `<span class="edition-chip">${esc(ed.name)} <strong>${esc(ed.price)}</strong></span>`).join("")}${product.editions.length > 3 ? `<span class="inline-flex items-center px-1 font-mono text-[0.62rem] text-op-muted">+${product.editions.length - 3}</span>` : ""}</div>` : "";
  const tech = Array.isArray(product.tech) && product.tech.length ? `<span class="inline-flex items-center gap-1 rounded-full border border-op-line bg-op-card px-2.5 py-0.5 font-mono text-[0.6rem] uppercase tracking-[0.12em] text-op-muted">${esc(product.tech[0])}${product.tech.length > 1 ? ` +${product.tech.length - 1}` : ""}</span>` : "";
  const currency = product.currency || "";
  const price = product.price;
  const priceChip = price !== void 0 && price !== null ? Number(price) <= 0 ? '<span class="inline-flex items-center rounded-full border border-op-live/40 bg-op-live/10 px-2.5 py-0.5 font-mono text-[0.6rem] uppercase tracking-[0.12em] text-op-live">free</span>' : `<span class="inline-flex items-center gap-1 rounded-full border border-op-line bg-op-card px-2.5 py-0.5 font-mono text-[0.6rem] uppercase tracking-[0.12em] text-op-ink">${esc(price)}${currency ? ` <em class="not-italic text-op-muted">${esc(currency)}</em>` : ""}</span>` : "";
  const languageChip = product.language && product.language !== "en" ? `<span class="inline-flex items-center rounded-full border border-op-line bg-op-card px-2 py-0.5 font-mono text-[0.55rem] uppercase tracking-[0.12em] text-op-muted">${esc(product.language)}</span>` : "";
  const category = esc(product.category || product.tag || "product");
  return `<a href="${href}"${externalAttrs} class="card reveal group flex flex-col gap-3 p-6 hover:-translate-y-0.5" ${REVEAL} style="--reveal-i: ${index}">
  <div class="flex items-start justify-between gap-3">
    ${productLogoMarkup(product)}
    <div class="flex flex-col items-end gap-1.5">
      <div class="flex items-center gap-1.5">
        ${status}
        <button type="button" data-open-brand="${esc(product.slug || "")}" aria-label="${esc(product.title)} brand kit" title="Brand kit — the story behind the mark" class="inline-flex h-7 w-7 items-center justify-center rounded-full border border-op-line bg-op-card text-op-muted transition-colors hover:border-op-link/50 hover:text-op-link"><svg class="h-3.5 w-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path stroke-linecap="round" d="M12 11v5M12 8h.01"/></svg></button>
      </div>
      <span class="badge badge-primary">${category}</span>
    </div>
  </div>
  <h3 class="font-display text-[1.05rem] font-semibold text-op-ink transition-colors group-hover:text-op-link">${esc(product.title)}</h3>
  ${version}${tagline}${description}${editions}
  <div class="mt-auto flex flex-wrap items-center gap-2 pt-2">
    <span class="font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-link">View product →</span>
    ${tech}${priceChip}${languageChip}
  </div>
</a>`;
}
function productGridMarkup(products) {
  return products.map((product, index) => productCardMarkup(product, index)).join("\n");
}
function productSlugKey(products) {
  return products.map((p) => String(p.slug || p.title || "")).filter(Boolean).join("|");
}

const $$Astro$1 = createAstro("https://landing.custom-platform");
const $$ProductGrid = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$1, $$props, $$slots);
  Astro2.self = $$ProductGrid;
  const {
    products = [],
    excludeSlug = "",
    catalog,
    filter = "",
    className = "grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3"
  } = Astro2.props;
  const ssrKey = productSlugKey(products);
  const markup = products.length ? productGridMarkup(products) : "";
  const configJson = JSON.stringify({ ssrKey, excludeSlug, catalog: catalog ?? null, filter });
  return renderTemplate`${maybeRenderHead()}<div${addAttribute(`productGrid(${configJson})`, "x-data")} data-island="product-grid" data-product-grid> <!-- Quiet empty state — swapped into the target by the client when the
       store catalog is (or becomes) empty. Lives OUTSIDE the replaced
       target so innerHTML re-renders never destroy it. --> <template data-product-grid-empty> <p class="col-span-full rounded-xl border border-op-line bg-op-card p-8 text-center text-sm text-op-muted">
The product catalog is not available right now.
</p> </template> <div${addAttribute(className, "class")} data-product-grid-target aria-live="polite"> ${markup ? renderTemplate`${renderComponent($$result, "Fragment", Fragment, {}, { "default": ($$result2) => renderTemplate`${unescapeHTML(markup)}` })}` : renderTemplate`<p class="col-span-full rounded-xl border border-op-line bg-op-card p-8 text-center text-sm text-op-muted">
The product catalog is not available right now.
</p>`} </div> </div>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/ProductGrid.astro", void 0);

const $$Astro = createAstro("https://landing.custom-platform");
const $$Index = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$Index;
  let siteSettings;
  let navData;
  let pageData;
  try {
    [siteSettings, navData, pageData] = await Promise.all([
      cachedSiteSettings(),
      cachedNavigation(Astro2.url.pathname),
      cachedPageData("home")
    ]);
  } catch {
  }
  const pageHero = pageData?.hero;
  const pageCta = pageData?.cta;
  const learningTeaser = pageData?.learning_teaser || void 0;
  const hasEditorialHero = Boolean(pageHero?.title && pageHero?.subtitle && pageHero?.primary_cta?.href);
  const pageStats = pageData?.stats;
  const pageFeatures = pageData?.features;
  const outcomeData = pageData?.outcomes?.[0];
  const blogHead = sectionHead(pageData, "blog");
  const readingPosts = (pageData?.blog ?? []).map((p) => ({
    title: String(p.title || ""),
    slug: String(p.slug || ""),
    category: String(p.category || ""),
    readTime: String(p.read_time || ""),
    excerpt: String(p.excerpt || "")
  }));
  const techStats = pageStats?.map((s) => ({
    label: String(s.label || ""),
    value: Number(s.value || 0),
    suffix: String(s.suffix || "")
  }));
  const stackItems = pageFeatures?.map((f) => ({
    icon: String(f.icon || "M12 2l8 4v6c0 5-3.5 8-8 10-4.5-2-8-5-8-10V6l8-4z"),
    title: String(f.title || ""),
    description: String(f.description || "")
  }));
  const productCards = (pageData?.products || []).map((product) => ({
    title: String(product.title || ""),
    slug: String(product.slug || ""),
    tag: String(product.category || ""),
    description: String(product.excerpt || product.tagline || ""),
    tagline: String(product.tagline || ""),
    version: String(product.version || ""),
    href: String(product.href || `/products/${product.slug}/`),
    logo_style: String(product.logo_style || ""),
    status: String(product.status || ""),
    editions: Array.isArray(product.editions) ? product.editions : [],
    // The first edition's offer chip (e.g. the Community edition's
    // "Offline-first · open source") surfaces on the card, mirroring the
    // badge-offer treatment on the product detail page.
    offer_label: Array.isArray(product.editions) ? String(product.editions.find((e) => e.offer_label)?.offer_label || "") : "",
    tech: Array.isArray(product.tech) ? product.tech : [],
    external: String(product.href || "").startsWith("http")
  }));
  return renderTemplate`${renderComponent($$result, "Layout", $$Layout, { "title": pageData?.title, "description": pageData?.search_description, "navItems": navData?.nav_items, "siteSettings": siteSettings, "pageData": pageData, "pageSlug": "home" }, { "default": async ($$result2) => renderTemplate` ${renderComponent($$result2, "Hero", $$Hero, { "eyebrow": pageHero?.badge || "engineering outcomes \xB7 custom-platform", "heading": hasEditorialHero ? pageHero?.title : "Build faster. Scale smarter. Spend less.", "accent": hasEditorialHero && pageHero?.accent ? pageHero.accent : "with confidence", "intro": hasEditorialHero && pageHero?.subtitle ? pageHero.subtitle : "AI agents, cloud platforms, and automation systems engineered for growth \u2014 with less operational complexity and a clearer path to the next release.", "primaryCta": hasEditorialHero && pageHero?.primary_cta ? { label: pageHero.primary_cta.label, href: pageHero.primary_cta.href } : { label: "Book a strategy session", href: "/contact/" }, "secondaryCta": hasEditorialHero && pageHero?.secondary_cta ? { label: pageHero.secondary_cta.label, href: pageHero.secondary_cta.href } : { label: "View our work", href: "/projects/" }, "status": "200 OK \xB7 text/html", "trustedBy": pageHero?.trusted_by, "variant": "cinematic" })}  ${learningTeaser ? renderTemplate`${maybeRenderHead()}<section class="container-fusion" style="padding-block:2.5rem 0;"> <a${addAttribute(String(learningTeaser.href || "/webinars/"), "href")} class="card reveal flex items-center justify-between gap-5 px-6 py-5 transition-colors hover:border-op-link/40" aria-label="Browse the webinar library" x-data x-intersect="$el.classList.add('reveal-visible')"> <span class="flex min-w-0 items-center gap-4"> <span class="product-logo" data-brand="structa" aria-hidden="true" style="width:2.5rem;height:2.5rem;flex:none;"> <svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 6h20v20H4z" stroke-linejoin="round"></path><path d="M9 13l3.5 3.5L9 20" stroke-linecap="round" stroke-linejoin="round"></path><path d="M15 20h6" stroke-linecap="round"></path></svg> </span> <span class="min-w-0"> <span class="block font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-muted">${String(learningTeaser.kicker || "")}</span> <strong class="mt-1 block font-display text-[1.05rem] font-semibold text-op-ink">${String(learningTeaser.title || "")}</strong> </span> </span> <span class="flex-none font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-link">${String(learningTeaser.cta || "")} →</span> </a> </section>` : null} ${outcomeData ? renderTemplate`${renderComponent($$result2, "OutcomeFramework", $$OutcomeFramework, { "eyebrow": String(outcomeData.eyebrow || ""), "heading": String(outcomeData.heading || ""), "intro": String(outcomeData.intro || ""), "metrics": (outcomeData.metrics || []).map((m) => ({ value: String(m.value || ""), label: String(m.label || ""), detail: String(m.detail || "") })), "problems": (outcomeData.problems || []).map(String), "switchEyebrow": String(outcomeData.switch_eyebrow || ""), "switchTitle": String(outcomeData.switch_title || ""), "switchIntro": String(outcomeData.switch_intro || ""), "switchCtaLabel": String(outcomeData.switch_cta_label || ""), "switchCtaHref": String(outcomeData.switch_cta_href || ""), "outcomes": (outcomeData.outcomes || []).map((o) => ({ title: String(o.title || ""), problem: String(o.problem || ""), solution: String(o.solution || ""), outcome: String(o.outcome || "") })), "benefitsEyebrow": String(outcomeData.benefits_eyebrow || ""), "benefitsTitle": String(outcomeData.benefits_title || ""), "servicesLinkLabel": String(outcomeData.services_link_label || ""), "servicesLinkHref": String(outcomeData.services_link_href || ""), "deliveryEyebrow": String(outcomeData.delivery_eyebrow || ""), "deliveryTitle": String(outcomeData.delivery_title || ""), "steps": (outcomeData.steps || []).map(String), "journeyEyebrow": String(outcomeData.journey_eyebrow || ""), "journeyTitle": String(outcomeData.journey_title || ""), "journeyIntro": String(outcomeData.journey_intro || ""), "journeyNodes": (outcomeData.journey_nodes || []).map(String), "journeyCaption": String(outcomeData.journey_caption || ""), "roiEyebrow": String(outcomeData.roi_eyebrow || ""), "roiTitle": String(outcomeData.roi_title || ""), "roiIntro": String(outcomeData.roi_intro || ""), "roiPeopleLabel": String(outcomeData.roi_people_label || ""), "roiHoursLabel": String(outcomeData.roi_hours_label || ""), "roiRateLabel": String(outcomeData.roi_rate_label || ""), "roiOutputLabel": String(outcomeData.roi_output_label || ""), "roiNote": String(outcomeData.roi_note || ""), "faqs": (outcomeData.faqs || []).map((f) => ({ question: String(f.question || ""), answer: String(f.answer || "") })), "bandEyebrow": String(outcomeData.band_eyebrow || ""), "bandTitle": String(outcomeData.band_title || ""), "bandIntro": String(outcomeData.band_intro || ""), "bandCtaLabel": String(outcomeData.band_cta_label || ""), "bandCtaHref": String(outcomeData.band_cta_href || "") })}` : null} ${techStats?.length ? renderTemplate`${renderComponent($$result2, "Stats", $$Stats, { "stats": techStats })}` : null} ${stackItems?.length ? (() => {
    const featured = stackItems[0];
    const rest = stackItems.slice(1);
    const lastSpans = rest.length > 0 && rest.length % 2 === 1;
    return renderTemplate`<section class="doc-sheet bg-op-paper py-20 md:py-24"> <div class="container-fusion"> <div class="mb-14 max-w-2xl"> <h2 class="font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl"> ${pageFeatures?.[0]?.title || pageData?.title} </h2> <p class="mt-3 max-w-xl text-op-muted"> ${pageFeatures?.[0]?.description || pageData?.search_description} </p> </div> <div class="grid grid-cols-1 gap-5 md:grid-cols-2"> <div class="reveal card-gradient group relative flex flex-col gap-5 p-6 md:col-span-2 md:flex-row md:items-center md:gap-8 md:p-8" x-data x-intersect="$el.classList.add('reveal-visible')"> <div class="inline-flex h-12 w-12 flex-shrink-0 items-center justify-center rounded-md border border-op-paper/15 bg-op-paper/10 text-op-link"> <svg class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round"${addAttribute(featured.icon, "d")}></path> </svg> </div> <div> <h3 class="mb-2 font-display text-[1.05rem] font-semibold text-op-paper">${featured.title}</h3> <p class="text-sm leading-relaxed text-op-paper/75">${featured.description}</p> </div> </div> ${rest.map((item, i) => {
      const isLast = i === rest.length - 1;
      return renderTemplate`<div${addAttribute([
        "reveal card group relative p-6",
        isLast && lastSpans ? "md:col-span-2" : ""
      ], "class:list")} x-data x-intersect="$el.classList.add('reveal-visible')"${addAttribute(`--reveal-i: ${i + 1}`, "style")}> <div class="mb-4 inline-flex h-10 w-10 items-center justify-center rounded-md border border-op-line bg-op-card text-op-link transition-colors duration-300 group-hover:border-op-link"> <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round"${addAttribute(item.icon, "d")}></path> </svg> </div> <h3 class="mb-2 font-display text-[1.05rem] font-semibold text-op-ink">${item.title}</h3> <p class="text-sm leading-relaxed text-op-muted">${item.description}</p> </div>`;
    })} </div> </div> </section>`;
  })() : null} <section id="products" class="doc-sheet bg-op-paper py-20 md:py-28"> <div class="container-fusion"> <div class="mb-12 max-w-2xl"> <p class="tag-marker mb-4">products</p> <h2 class="font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">
Tools we run the room on
</h2> <p class="mt-3 max-w-xl text-op-muted">
The audience layer, the running order, the room plan and the report — the same four
          tools we run our own conferences, webinars and award nights on.
</p> </div> <!-- Products preview — server-rendered at build time, then kept in sync
           with the Redux products slice by the client ProductGrid. --> ${renderComponent($$result2, "ProductGrid", $$ProductGrid, { "products": productCards })} </div> </section>  ${readingPosts.length ? renderTemplate`<section class="doc-sheet bg-op-card py-20 md:py-24"> <div class="container-fusion"> <div class="mb-10 max-w-2xl"> ${blogHead?.eyebrow && renderTemplate`<p class="tag-marker mb-4">${blogHead.eyebrow}</p>`} <h2 class="font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">${blogHead?.title}</h2> ${blogHead?.description && renderTemplate`<p class="mt-3 text-op-muted">${blogHead.description}</p>`} </div> <div class="grid grid-cols-1 gap-5 md:grid-cols-2"> ${readingPosts.map((post) => renderTemplate`<a${addAttribute(`/blog/${post.slug}/`, "href")} class="card reveal group flex flex-col gap-2 p-6 transition-colors hover:border-op-link/40" x-data x-intersect="$el.classList.add('reveal-visible')"> <div class="flex flex-wrap items-center gap-2 font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-muted"> ${post.category && renderTemplate`<span class="text-op-link">${post.category}</span>`} ${post.readTime && renderTemplate`<span>${post.readTime}</span>`} </div> <h3 class="font-display text-[1.05rem] font-semibold text-op-ink transition-colors group-hover:text-op-link">${post.title}</h3> ${post.excerpt && renderTemplate`<p class="text-sm leading-relaxed text-op-muted">${post.excerpt}</p>`} <span class="mt-auto inline-flex items-center gap-1 pt-2 font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-link">Read more <span aria-hidden="true">→</span></span> </a>`)} </div> </div> </section>` : null}${renderComponent($$result2, "CTA", $$CTA, { "heading": pageCta?.title, "intro": pageCta?.subtitle, "ctaLabel": pageCta?.primary_cta?.label, "ctaHref": pageCta?.primary_cta?.href, "secondaryCta": pageCta?.secondary_cta ? { label: pageCta.secondary_cta.label, href: pageCta.secondary_cta.href } : void 0 })} ${renderComponent($$result2, "Toast", $$Toast, {})} ${renderComponent($$result2, "HtmxBootstrap", $$HtmxBootstrap, {})} ` })} ${renderScript($$result, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/index.astro?astro&type=script&index=0&lang.ts")}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/index.astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/index.astro";
const $$url = "";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: $$Index,
  file: $$file,
  url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
