import { c as createAstro, a as createComponent, m as maybeRenderHead, d as addAttribute, b as renderTemplate, r as renderComponent, F as Fragment } from '../../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { c as cachedSiteSettings, a as cachedNavigation, b as cachedPageData, $ as $$Layout, d as fetchPageList } from '../../chunks/Layout_D8SAhnx1.mjs';
import { a as $$Skeleton, $ as $$Hero } from '../../chunks/Hero_r0MTxr8h.mjs';
import 'clsx';
import { $ as $$CTA } from '../../chunks/CTA_BHvmxtxc.mjs';
import { $ as $$Breadcrumb } from '../../chunks/Breadcrumb_BC14uM48.mjs';
import { $ as $$ContentError } from '../../chunks/ContentError_DpCmldOL.mjs';
import { $ as $$HtmxBootstrap } from '../../chunks/HtmxBootstrap_DjKEgiYu.mjs';
import { $ as $$Toast } from '../../chunks/Toast_Bt0iIehT.mjs';
export { renderers } from '../../renderers.mjs';

const $$Astro$4 = createAstro("https://landing.custom-platform");
const $$Accordion = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$4, $$props, $$slots);
  Astro2.self = $$Accordion;
  const { items } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<div class="space-y-3" x-data="{ open: null, toggle(id) { this.open = this.open === id ? null : id; } }"> ${items.map((item, i) => renderTemplate`<div class="card overflow-hidden transition-shadow"${addAttribute(`open === ${i} ? 'border-op-link ring-1 ring-op-link/25' : ''`, ":class")}> <button type="button" class="flex w-full items-center gap-4 px-5 py-4 text-left"${addAttribute(`toggle(${i})`, "@click")}${addAttribute(`(open === ${i}).toString()`, ":aria-expanded")}> <span class="shrink-0 font-mono text-[0.68rem] uppercase tracking-[0.14em] text-op-link" aria-hidden="true">
Q${String(i + 1).padStart(2, "0")} </span> <span class="flex-1 font-display text-[0.98rem] font-semibold text-op-ink">${item.question}</span> <svg class="h-4 w-4 flex-shrink-0 text-op-muted transition-transform duration-300"${addAttribute(`open === ${i} ? 'rotate-180 text-op-link' : ''`, ":class")} fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"></path> </svg> </button> <div${addAttribute(`open === ${i}`, "x-show")} x-collapse> <div class="flex gap-4 px-5 pb-5 pl-[4.2rem]"> <p class="text-sm leading-relaxed text-op-muted">${item.answer}</p> </div> </div> </div>`)} </div>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/Accordion.astro", void 0);

const $$Astro$3 = createAstro("https://landing.custom-platform");
const $$FAQ = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$3, $$props, $$slots);
  Astro2.self = $$FAQ;
  const {
    heading,
    intro,
    items,
    searchable = true
  } = Astro2.props;
  const itemsJson = JSON.stringify(items);
  return renderTemplate`${maybeRenderHead()}<section id="faq" class="faq"> <div class="container-fusion"> <div class="faq__header"> ${heading && renderTemplate`<h2 class="page-section__title">${heading}</h2>`} ${intro && renderTemplate`<p class="text-op-muted">${intro}</p>`} </div> <div data-hydrate-skeleton> ${renderComponent($$result, "Skeleton", $$Skeleton, { "variant": "faq-list", "count": items.length })} </div> <div data-hydrate-content class="mx-auto max-w-2xl"${addAttribute(`{ query: '', items: ${itemsJson} }`, "x-data")}> ${searchable && renderTemplate`<div class="faq__search"> <div class="relative"> <svg class="absolute left-4 top-1/2 h-5 w-5 -translate-y-1/2 text-op-muted/60" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-4.3-4.3M17 10a7 7 0 11-14 0 7 7 0 0114 0z"></path> </svg> <input type="search" x-model="query" class="input-field !pl-11 !py-3" placeholder="Search the FAQ…" aria-label="Search frequently asked questions"> </div> <p class="mt-3 text-center font-mono text-[0.72rem] uppercase tracking-wider text-op-muted" x-show="query.length > 0" x-cloak x-text="\`\${items.filter(i => i.question.toLowerCase().includes(query.toLowerCase()) || i.answer.toLowerCase().includes(query.toLowerCase())).length} match(es)\`"></p> </div>`} <div class="faq__list"> ${items.map((item, i) => renderTemplate`<div${addAttribute(`query === '' || items[${i}].question.toLowerCase().includes(query.toLowerCase()) || items[${i}].answer.toLowerCase().includes(query.toLowerCase())`, "x-show")} x-cloak> ${renderComponent($$result, "Accordion", $$Accordion, { "items": [item] })} </div>`)} </div> </div> </div> </section>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/blocks/FAQ.astro", void 0);

const $$Astro$2 = createAstro("https://landing.custom-platform");
const $$Gallery = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$2, $$props, $$slots);
  Astro2.self = $$Gallery;
  const { eyebrow, title, description, display = "grid", items = [] } = Astro2.props;
  if (!items.length) return;
  return renderTemplate`${maybeRenderHead()}<section class="doc-sheet bg-op-paper py-20 md:py-24" data-gsap="gallery"> <div class="container-fusion"> ${eyebrow && renderTemplate`<p class="tag-marker mb-4">${eyebrow}</p>`} ${title && renderTemplate`<h2 class="mb-4 font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">${title}</h2>`} ${description && renderTemplate`<p class="mb-10 max-w-2xl text-op-muted">${description}</p>`} ${display === "carousel" ? renderTemplate`<!--- ── Carousel: horizontal snap scroll ── -->
      <div x-data="{ index: 0, count: 0 }" x-init="count = $el.querySelectorAll('.gallery-item').length" role="region"${addAttribute(title || "Product gallery", "aria-label")} class="relative"> <div class="gallery-carousel flex gap-4 overflow-x-auto snap-x snap-mandatory scrollbar-hide pb-4" @scroll.debounce.50ms="index = Math.round($el.scrollLeft / ($el.firstElementChild?.getBoundingClientRect().width || 320))"> ${items.map((media) => renderTemplate`<div class="gallery-item flex-shrink-0 snap-center" style="width: min(85vw, 640px)" data-gsap="gallery-child"> <div class="overflow-hidden rounded-xl border border-op-line bg-op-card"> ${media.kind === "video" ? renderTemplate`${renderComponent($$result, "Fragment", Fragment, {}, { "default": ($$result2) => renderTemplate` <video${addAttribute(media.url, "src")}${addAttribute(media.poster || void 0, "poster")} controls muted playsinline preload="metadata"${addAttribute(media.alt || media.label || "Product preview", "aria-label")} class="block aspect-[16/10] w-full object-cover" onerror="this.hidden=true;this.nextElementSibling.hidden=false;"></video> <p hidden class="preview-media-fallback p-5 text-sm text-op-muted" role="status">
Video preview unavailable. <a${addAttribute(media.url, "href")}>Open the recording</a>.
</p> ` })}` : renderTemplate`${renderComponent($$result, "Fragment", Fragment, {}, { "default": ($$result2) => renderTemplate` <img${addAttribute(media.url, "src")}${addAttribute(media.alt || media.label || "Product preview", "alt")} loading="lazy" decoding="async" class="block aspect-[16/10] w-full object-cover object-top" onerror="this.hidden=true;this.nextElementSibling.hidden=false;"> <p hidden class="preview-media-fallback p-5 text-sm text-op-muted" role="status">
Preview unavailable. <a${addAttribute(media.url, "href")}>Open this capture</a>.
</p> ` })}`} </div> ${media.label && renderTemplate`<p class="mt-2 font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-muted">${media.label}</p>`} </div>`)} </div>  <div class="mt-3 flex justify-center gap-1.5" aria-hidden="true" x-show="count > 1"> ${items.map((_, i) => renderTemplate`<button type="button" class="h-2 w-2 rounded-full bg-op-line transition-colors hover:bg-op-link/50" :class="{ '!bg-op-link !w-5': index === String(i) }" @click="document.querySelector('.gallery-carousel')?.children[String(i)]?.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'start' })"><span class="sr-only">Slide ${i + 1}</span></button>`)} </div> </div>` : display === "stack" ? renderTemplate`<!--- ── Stack: full-bleed with lightbox ── -->
      <div x-data="{ lightbox: null }" class="gallery-stack space-y-6"> ${items.map((media) => renderTemplate`<div class="gallery-item cursor-pointer overflow-hidden rounded-xl border border-op-line bg-op-card transition hover:border-op-link/40" data-gsap="gallery-child" @click="lightbox = $el.querySelector('img')?.src || $el.querySelector('video')?.src || null"> ${media.kind === "video" ? renderTemplate`<video${addAttribute(media.url, "src")} controls muted playsinline preload="metadata" class="block aspect-[16/10] w-full bg-op-card"></video>` : renderTemplate`<img${addAttribute(media.url, "src")}${addAttribute(media.alt || media.label || "Product preview", "alt")} loading="lazy" decoding="async" class="block aspect-[16/10] w-full bg-op-card object-cover object-top">`} ${media.label && renderTemplate`<div class="flex items-center justify-between px-5 py-3"> <span class="font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-muted">${media.label}</span> </div>`} </div>`)}  <div x-show="lightbox" x-cloak x-transition:enter="transition ease-out duration-200" x-transition:enter-start="opacity-0" x-transition:enter-end="opacity-100" class="fixed inset-0 z-50 flex items-center justify-center bg-op-ink/80 p-8" @click.self="lightbox = null" @keydown.escape.window="lightbox = null"> <div x-show="lightbox" x-transition:enter="transition ease-out duration-200" x-transition:enter-start="opacity-0" x-transition:enter-end="opacity-100" class="fixed inset-0 z-50 flex items-center justify-center bg-op-ink/80 p-8" role="dialog" aria-modal="true" aria-label="Media preview" @click.self="lightbox = null" @keydown.escape.window="lightbox = null"> <img :src="lightbox" alt="" decoding="async" class="max-h-[90vh] max-w-full rounded-lg"> <button @click="lightbox = null" aria-label="Close preview" class="absolute top-4 right-4 rounded-full bg-op-paper p-2 text-op-ink focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-op-primary">✕</button> </div> </div> </div>` : renderTemplate`<!--- ── Grid (default): responsive 2-3 column ── -->
      <div class="gallery-grid grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3"> ${items.map((media) => renderTemplate`<div class="gallery-item overflow-hidden rounded-xl border border-op-line bg-op-card transition hover:-translate-y-0.5 hover:border-op-link/40 hover:shadow-lg" data-gsap="gallery-child"> ${media.kind === "video" ? renderTemplate`${renderComponent($$result, "Fragment", Fragment, {}, { "default": ($$result2) => renderTemplate` <video${addAttribute(media.url, "src")}${addAttribute(media.poster || void 0, "poster")} controls muted playsinline preload="metadata"${addAttribute(media.alt || media.label || "Product preview", "aria-label")} class="block aspect-[16/10] w-full object-cover" onerror="this.hidden=true;this.nextElementSibling.hidden=false;"></video> <p hidden class="preview-media-fallback p-5 text-sm text-op-muted" role="status">
Video unavailable. <a${addAttribute(media.url, "href")}>Open the recording</a>.
</p> ` })}` : renderTemplate`${renderComponent($$result, "Fragment", Fragment, {}, { "default": ($$result2) => renderTemplate` <img${addAttribute(media.url, "src")}${addAttribute(media.alt || media.label || "Product preview", "alt")} loading="lazy" decoding="async" class="block aspect-[16/10] w-full object-cover object-top" onerror="this.hidden=true;this.nextElementSibling.hidden=false;"> <p hidden class="preview-media-fallback p-5 text-sm text-op-muted" role="status">
Preview unavailable. <a${addAttribute(media.url, "href")}>Open this capture</a>.
</p> ` })}`} ${media.label && renderTemplate`<div class="flex items-center justify-between border-t border-op-line/60 px-5 py-3"> <span class="font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-muted">${media.label}</span> </div>`} </div>`)} </div>`} </div> </section>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/blocks/Gallery.astro", void 0);

const $$Astro$1 = createAstro("https://landing.custom-platform");
const $$ProductLogo = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$1, $$props, $$slots);
  Astro2.self = $$ProductLogo;
  const { style = "spark", className = "" } = Astro2.props;
  const logoStyle = style || "spark";
  const brandByStyle = {
    spark: "signalroom",
    ascent: "runbook",
    isometric: "seatmap",
    research: "debrief",
    crest: "structa"
  };
  const brand = brandByStyle[logoStyle] ?? "structa";
  return renderTemplate`${maybeRenderHead()}<span${addAttribute(["product-logo", className], "class:list")}${addAttribute(brand, "data-brand")}> ${logoStyle === "spark" ? (
    // Signalroom — a live signal held inside a bracket: the room's question,
    // caught and turned into a result the whole room can see.
    renderTemplate`<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"> <path d="M6 4v24M26 4v24" stroke-linecap="round"></path> <path d="M16 7.5l2.6 6.4 6.4 2.6-6.4 2.6L16 25.5l-2.6-6.4L7 16.5l6.4-2.6L16 7.5z" stroke-linejoin="round"></path> <path d="M11.4 20.6l-2.2 5M20.6 20.6l2.2 5" stroke-linecap="round"></path> </svg>`
  ) : logoStyle === "ascent" ? (
    // Runbook — the programme as a rising path: each step is a moment in the
    // running order, with a verified check at the point it goes live.
    renderTemplate`<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"> <path d="M4 26h7v-7h7v-7h7" stroke-linecap="round" stroke-linejoin="round"></path> <path d="M24.8 12.2l2.4 2.4 4-4.4" stroke-linecap="round" stroke-linejoin="round"></path> <path d="M4 6v20" stroke-linecap="round"></path> </svg>`
  ) : logoStyle === "isometric" ? (
    // Seatmap — a floorplan in perspective: tables as planes, one axis the
    // walk between them.
    renderTemplate`<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"> <path d="M16 3l11 6v14L16 29 5 23V9l11-6z" stroke-linejoin="round"></path> <path d="M5 9l11 6 11-6M16 15v14" stroke-linejoin="round"></path> <path d="M16 10.5l5.8 3.2v6.6L16 23.5l-5.8-3.2v-6.6l5.8-3.2z" stroke-linejoin="round"></path> <path d="M10.2 13.7l5.8 3.2 5.8-3.2M16 16.9v6.6" stroke-linejoin="round"></path> </svg>`
  ) : logoStyle === "research" ? (
    // Debrief — a focused centre with intersecting paths: every answer is
    // traced back to the evidence that produced it.
    renderTemplate`<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"> <circle cx="16" cy="16" r="9"></circle> <path d="M16 7v18M7 16h18" stroke-linecap="round"></path> <circle cx="16" cy="16" r="2.5" fill="currentColor" stroke="none"></circle> </svg>`
  ) : (
    // House fallback — crest mark in the structa hue (used by site chrome and
    // any product that does not carry its own identity).
    renderTemplate`<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"> <path d="M16 2.5l11.5 4v9.5c0 6.8-4.9 11.6-11.5 13.5C9.4 27.6 4.5 22.8 4.5 16.5V6.5L16 2.5z" stroke-linejoin="round"></path> <path d="M9.5 19.5h13" stroke-linecap="round"></path> <path d="M11.8 14.8l2.9 2.9 5.8-6.3" stroke-linecap="round" stroke-linejoin="round"></path> </svg>`
  )} </span>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/ProductLogo.astro", void 0);

const $$StackLinks = createComponent(($$result, $$props, $$slots) => {
  return renderTemplate`${maybeRenderHead()}<section class="container-fusion" style="padding-top:1.5rem;"> <div class="card flex flex-wrap items-center justify-between gap-5 p-6"> <div class="max-w-xl"> <p class="tag-marker mb-2">stack</p> <p class="m-0 text-[0.95rem] leading-relaxed text-op-text/80">
Every product ships on the AHA stack — server-rendered HTML, HTMX
        fragments, Alpine micro-interactions — with Wagtail content and
        allauth auth behind it. Or bring us in to build yours.
</p> </div> <div class="flex flex-wrap items-center gap-3"> <a href="/services/benefits/" class="btn-primary !px-5 !py-2.5 text-sm">
The stack
<svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.4" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M9 5l7 7-7 7"></path> </svg> </a> <a href="/services/" class="btn-secondary !px-5 !py-2.5 text-sm">Services →</a> </div> </div> </section>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/StackLinks.astro", void 0);

const $$Astro = createAstro("https://landing.custom-platform");
async function getStaticPaths() {
  try {
    const list = await fetchPageList();
    const slugs = list.pages.filter((p) => p.type === "ProductPage").map((p) => p.slug);
    return slugs.map((slug) => ({ params: { slug } }));
  } catch {
    return [];
  }
}
const $$slug = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$slug;
  const { slug } = Astro2.params;
  let siteSettings;
  let navData;
  let pageData;
  try {
    [siteSettings, navData, pageData] = await Promise.all([
      cachedSiteSettings(),
      cachedNavigation(Astro2.url.pathname),
      cachedPageData(slug)
    ]);
  } catch {
  }
  const pageHero = pageData?.hero;
  const pageCta = pageData?.cta;
  const pageTech = pageData?.tech;
  const pageEditions = pageData?.editions;
  const pageComparison = pageData?.comparison;
  const pageApplications = pageData?.applications?.[0];
  const pagePreviewGallery = pageData?.preview_gallery;
  const pageFeatures = pageData?.features;
  const pageFaq = pageData?.faq;
  const pageGallery = pageData?.gallery;
  const pageProfile = pageData?.profile?.[0];
  const profileIcp = pageProfile?.icps || [];
  const profileReports = pageProfile?.reports || [];
  const techItems = pageTech?.map((t) => String(t || "")).filter(Boolean);
  const editions = pageEditions?.map((e) => ({
    name: String(e.name || ""),
    tagline: String(e.tagline || ""),
    price: String(e.price || ""),
    period: String(e.period || ""),
    features: e.features || [],
    offerLabel: String(e.offer_label || ""),
    offerOldPrice: String(e.offer_old_price || ""),
    cta: { label: String(e.cta_label || ""), href: String(e.cta_href || "") },
    previewHref: String(e.preview_href || ""),
    tier: String(e.tier || "default")
  }));
  function editionCardClass(tier) {
    if (tier === "featured") return "edition__card--featured md:-translate-y-1";
    if (tier === "managed") return "edition__card--managed overflow-hidden";
    if (tier === "outline") return "edition__card--outline";
    return "";
  }
  const firstEditionPreviewHref = editions?.find((edition) => edition.previewHref)?.previewHref;
  const comparison = pageComparison?.[0] && {
    eyebrow: String(pageComparison[0].eyebrow || ""),
    title: String(pageComparison[0].title || ""),
    description: String(pageComparison[0].description || ""),
    columns: pageComparison[0].columns || [],
    rows: pageComparison[0].rows || []
  };
  const previewGallery = pagePreviewGallery?.map((media) => ({
    url: String(media.url || ""),
    kind: String(media.kind || "image"),
    poster: String(media.poster || ""),
    label: String(media.label || ""),
    alt: String(media.alt || "Product preview")
  })).filter((media) => media.url);
  const capabilities = pageFeatures?.map((f) => ({
    icon: String(f.icon || ""),
    title: String(f.title || ""),
    description: String(f.description || "")
  }));
  const faqItems = pageFaq?.map((f) => ({
    question: String(f.question || ""),
    answer: String(f.answer || "")
  }));
  return renderTemplate`${renderComponent($$result, "Layout", $$Layout, { "title": pageData?.title, "description": pageData?.search_description, "navItems": navData?.nav_items, "siteSettings": siteSettings, "pageData": pageData, "pageSlug": slug }, { "default": async ($$result2) => renderTemplate` ${renderComponent($$result2, "Breadcrumb", $$Breadcrumb, { "items": [{ label: "Home", href: "/" }, { label: "Awards", href: "/products/" }], "current": pageData?.title || slug })} ${pageData ? renderTemplate`${renderComponent($$result2, "Fragment", Fragment, {}, { "default": async ($$result3) => renderTemplate` ${renderComponent($$result3, "Hero", $$Hero, { "eyebrow": pageHero?.badge, "heading": pageHero?.title || pageData?.title, "accent": "", "intro": pageHero?.subtitle, "primaryCta": pageHero?.primary_cta ? { label: pageHero.primary_cta.label, href: pageHero.primary_cta.href } : void 0, "secondaryCta": pageHero?.secondary_cta ? { label: pageHero.secondary_cta.label, href: pageHero.secondary_cta.href } : void 0, "status": "200 OK \xB7 text/html \xB7 the product, in one response" })} ${renderComponent($$result3, "StackLinks", $$StackLinks, {})} ${pageData?.logo_style && renderTemplate`${maybeRenderHead()}<section class="container-fusion" style="padding-top:1.75rem"> <div class="product-lockup flex flex-wrap items-center gap-4"> ${renderComponent($$result3, "ProductLogo", $$ProductLogo, { "style": pageData.logo_style })} <div> <div> <h2 class="font-display text-2xl font-bold tracking-tight text-op-ink" style="margin:0">${pageData.title}</h2> ${pageData.version && renderTemplate`<p class="mt-0.5 font-mono text-[0.62rem] uppercase tracking-[0.14em] text-op-muted" style="margin:0">${pageData.version}</p>`} ${pageData.tagline && renderTemplate`<p class="mt-0.5 text-sm text-op-muted" style="margin:0">${pageData.tagline}</p>`} </div> </div> <button type="button"${addAttribute(slug, "data-open-brand")}${addAttribute(`${pageData.title} brand kit`, "aria-label")} title="Brand kit — the story behind the mark" class="ml-auto inline-flex items-center gap-2 rounded-full border border-op-line bg-op-card px-3.5 py-2 font-mono text-[0.62rem] uppercase tracking-[0.14em] text-op-muted transition-colors hover:border-op-link/50 hover:text-op-link"> <svg class="h-3.5 w-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"></circle><path stroke-linecap="round" d="M12 11v5M12 8h.01"></path></svg>
brand
</button> </div> </section>`}${pageData?.status === "development" && renderTemplate`<section class="container-fusion pt-6"> <span class="badge-dev" role="note">under development</span> <p class="mt-3 max-w-2xl text-sm text-op-muted">
This product is an early preview. Its APIs, editions and pricing may
        change before the 1.0 release. Treat what you see as a roadmap, not a contract.
</p> </section>`}${techItems?.length ? renderTemplate`<section class="doc-sheet bg-op-paper py-16 md:py-20"> <div class="container-fusion"> <div class="mb-8 max-w-2xl"> <h2 class="font-display text-2xl font-bold tracking-tight text-op-ink md:text-3xl">Built on</h2> </div> <div class="flex flex-wrap items-center justify-center gap-2.5"> ${techItems.map((t) => renderTemplate`<span class="inline-flex items-center rounded-md border border-op-line bg-op-card px-3 py-1.5 font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-muted">${t}</span>`)} </div> </div> </section>` : null}${editions?.length ? renderTemplate`<section id="editions" class="doc-sheet bg-op-surface py-20 md:py-24"> <div class="container-fusion"> <div class="mb-14 max-w-2xl"> <p class="tag-marker mb-4">editions &amp; pricing</p> <h2 class="mb-4 font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">Editions</h2> </div> <div${addAttribute(["grid grid-cols-1 items-stretch gap-6 md:grid-cols-2", editions.length === 4 ? "xl:grid-cols-4" : editions.length === 2 ? "lg:grid-cols-2" : "lg:grid-cols-3"], "class:list")}> ${editions.map((ed) => renderTemplate`<div${addAttribute(["card edition__card relative flex flex-col p-6 sm:p-8", editionCardClass(ed.tier)], "class:list")}> ${ed.tier === "featured" && renderTemplate`<span class="badge-primary absolute -top-3 left-1/2 -translate-x-1/2 whitespace-nowrap">most shipped</span>`} ${ed.tier === "managed" && renderTemplate`<span class="managed-ribbon" aria-hidden="true">managed</span>`} <p class="tag-marker mb-1">${ed.name}</p> ${ed.tagline && renderTemplate`<p class="mb-6 text-sm text-op-muted">${ed.tagline}</p>`} <div class="mb-7 flex flex-wrap items-baseline gap-2"> ${ed.offerOldPrice && renderTemplate`<span class="offer-old-price">${ed.offerOldPrice}</span>`} <span class="font-mono text-[2rem] font-semibold tracking-tight text-op-ink">${ed.price}</span> ${ed.period && renderTemplate`<span class="font-mono text-xs uppercase tracking-wider text-op-muted">${ed.period}</span>`} ${ed.offerLabel && renderTemplate`<span class="badge-offer self-center">${ed.offerLabel}</span>`} </div> <ul class="mb-8 space-y-2.5 border-t border-op-line pt-6 text-sm"> ${ed.features.map((f) => renderTemplate`<li class="flex items-start gap-2.5"> <svg class="mt-0.5 h-3.5 w-3.5 flex-shrink-0 text-op-link" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"></path> </svg> <span class="text-op-ink/80">${f}</span> </li>`)} </ul> <div class="mt-auto flex flex-wrap gap-2"> <a${addAttribute(ed.cta.href, "href")}${addAttribute(["w-full", ed.tier === "featured" ? "btn-primary" : "btn-secondary"], "class:list")}>${ed.cta.label}</a> ${ed.previewHref && renderTemplate`<a${addAttribute(ed.previewHref, "href")} class="w-full text-center font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-link transition-colors hover:text-op-ink">View edition preview →</a>`} </div> </div>`)} </div> </div> </section>` : null}${pageApplications?.applications?.length ? renderTemplate`<section id="applications" class="doc-sheet bg-op-surface py-20 md:py-24"> <div class="container-fusion"> <div class="mb-12 max-w-2xl"> ${pageApplications.eyebrow && renderTemplate`<p class="tag-marker mb-4">${pageApplications.eyebrow}</p>`} <h2 class="mb-4 font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">${pageApplications.title}</h2> ${pageApplications.description && renderTemplate`<p class="text-op-muted">${pageApplications.description}</p>`} </div> <div class="grid grid-cols-1 items-stretch gap-5 sm:grid-cols-2 lg:grid-cols-3"> ${pageApplications.applications.map((app, i) => renderTemplate`<a${addAttribute(app.href || app.url || "#", "href")} class="card application__card reveal p-6"${addAttribute(`--reveal-i: ${i}`, "style")} x-data x-intersect="$el.classList.add('reveal-visible')"> <div class="flex items-center justify-between gap-3"> <span class="tag-marker" style="margin:0">${app.name}</span> ${app.edition && renderTemplate`<span class="edition-chip">${app.edition}</span>`} </div> ${app.description && renderTemplate`<p class="mt-3 text-sm leading-relaxed text-op-muted">${app.description}</p>`} <span class="mt-auto font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-link">Open preview →</span> </a>`)} </div> </div> </section>` : null}${comparison?.rows?.length ? renderTemplate`<section id="comparison" class="doc-sheet bg-op-paper py-20 md:py-24"> <div class="container-fusion"> <div class="mb-12 max-w-2xl"> ${comparison.eyebrow && renderTemplate`<p class="tag-marker mb-4">${comparison.eyebrow}</p>`} <h2 class="mb-4 font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">${comparison.title}</h2> ${comparison.description && renderTemplate`<p class="text-op-muted">${comparison.description}</p>`} </div> <div class="overflow-x-auto rounded-xl border border-op-line bg-op-card"> <table class="w-full min-w-[640px] border-collapse text-left text-sm"> <thead> <tr class="border-b border-op-line bg-op-paper/60"> <th scope="col" class="px-4 py-3.5 font-mono text-[0.7rem] font-medium uppercase tracking-[0.14em] text-op-muted">Feature</th> ${comparison.columns.map((col) => renderTemplate`<th scope="col" class="px-4 py-3.5 text-center font-display text-[0.95rem] font-semibold text-op-ink">${col}</th>`)} </tr> </thead> <tbody> ${comparison.rows.map((row) => renderTemplate`<tr class="border-b border-op-line/50 last:border-b-0"> <th scope="row" class="px-4 py-3 align-top font-medium text-op-ink">${row.feature}</th> ${row.cells.map((cell) => renderTemplate`<td class="px-4 py-3 text-center"> ${cell === "Yes" ? renderTemplate`<span class="inline-flex items-center justify-center text-op-live" title="Included" aria-label="Included"> <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"></path></svg> </span>` : cell === "No" ? renderTemplate`<span class="inline-flex items-center justify-center text-op-muted/70" title="Not included" aria-label="Not included"> <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M6 6l12 12M18 6L6 18"></path></svg> </span>` : renderTemplate`<span class="text-op-text/80">${cell}</span>`} </td>`)} </tr>`)} </tbody> </table> </div> </div> </section>` : null}${previewGallery?.length ? renderTemplate`<section id="previews" class="doc-sheet bg-op-paper py-20 md:py-24" aria-labelledby="product-preview-title"> <div class="container-fusion"> <div class="mb-14 max-w-2xl"> <p class="tag-marker mb-4">product preview</p> <h2 id="product-preview-title" class="mb-4 font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">See it in motion</h2> <p class="text-op-muted">Real screens and captures from the editions, served from the same gallery as the focused preview pages.</p> </div> <div class="grid grid-cols-1 gap-6 md:grid-cols-2"> ${previewGallery.map((media, i) => renderTemplate`<figure class="preview-gallery__item card reveal overflow-hidden bg-op-card"${addAttribute(`--reveal-i: ${i}`, "style")} x-data x-intersect.once="$el.classList.add(&quot;reveal-visible&quot;)"> <div class="preview-gallery__media"> ${media.kind === "video" ? renderTemplate`${renderComponent($$result3, "Fragment", Fragment, {}, { "default": async ($$result4) => renderTemplate` <video${addAttribute(media.url, "src")}${addAttribute(media.poster || void 0, "poster")} controls muted playsinline preload="metadata"${addAttribute(media.alt || media.label || "Product preview video", "aria-label")} class="block aspect-[16/10] w-full object-cover object-top" onerror="this.hidden=true;this.nextElementSibling.hidden=false;">
Your browser cannot play this video.
</video> <p hidden class="preview-media-fallback p-5 text-sm text-op-muted" role="status">Video preview unavailable. <a${addAttribute(media.url, "href")}>Open the recording</a>.</p> ` })}` : renderTemplate`${renderComponent($$result3, "Fragment", Fragment, {}, { "default": async ($$result4) => renderTemplate` <img${addAttribute(media.url, "src")}${addAttribute(media.alt, "alt")} loading="lazy" decoding="async" class="block aspect-[16/10] w-full object-cover object-top" onerror="this.hidden=true;this.nextElementSibling.hidden=false;"> <p hidden class="preview-media-fallback p-5 text-sm text-op-muted" role="status">Preview unavailable. <a${addAttribute(media.url, "href")}>Open this capture</a>.</p> ` })}`} </div> ${media.label && renderTemplate`<figcaption class="border-t border-op-line px-4 py-3 font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-muted">${media.label}</figcaption>`} </figure>`)} </div> ${firstEditionPreviewHref && renderTemplate`<a${addAttribute(firstEditionPreviewHref, "href")} class="mt-6 inline-block font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-link transition-colors hover:text-op-ink">Open an edition preview →</a>`} </div> </section>` : null}${pageGallery?.length ? (() => {
    const gal = pageGallery[0];
    const items = (gal?.items || []).map((item) => ({
      url: String(item.url || ""),
      kind: String(item.kind || "image"),
      poster: String(item.poster || ""),
      label: String(item.label || ""),
      alt: String(item.alt || item.label || "Gallery preview")
    })).filter((m) => m.url);
    return items.length ? renderTemplate`${renderComponent($$result3, "Gallery", $$Gallery, { "eyebrow": gal?.eyebrow || "", "title": gal?.title || "", "description": gal?.description || "", "display": gal?.display || "grid", "items": items })}` : null;
  })() : null}${capabilities?.length ? renderTemplate`<section class="doc-sheet bg-op-surface py-20 md:py-24"> <div class="container-fusion"> <div class="mb-14 max-w-2xl"> <h2 class="mb-4 font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">What it ships</h2> </div> <div class="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3"> ${capabilities.map((cap, i) => renderTemplate`<div class="card reveal p-6" x-data x-intersect="$el.classList.add('reveal-visible')"${addAttribute(`--reveal-i: ${i}`, "style")}> <div class="mb-4 inline-flex h-10 w-10 items-center justify-center rounded-md border border-op-line bg-op-card text-op-link"> <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round"${addAttribute(cap.icon, "d")}></path> </svg> </div> <h3 class="mb-2 font-display text-[1.05rem] font-semibold text-op-ink">${cap.title}</h3> <p class="text-sm leading-relaxed text-op-muted">${cap.description}</p> </div>`)} </div> </div> </section>` : renderTemplate`${renderComponent($$result3, "ContentError", $$ContentError, { "label": "Product data unavailable" })}`}${pageProfile ? renderTemplate`<section id="profile" class="doc-sheet bg-op-paper py-20 md:py-24"> <div class="container-fusion"> <div class="mb-10 max-w-2xl"> ${pageProfile.eyebrow && renderTemplate`<p class="tag-marker mb-4">${pageProfile.eyebrow}</p>`} <h2 class="mb-4 font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">${pageProfile.title}</h2> ${pageProfile.icp_intro && renderTemplate`<p class="text-op-muted">${pageProfile.icp_intro}</p>`} </div> ${profileIcp.length ? renderTemplate`<div class="grid grid-cols-1 items-stretch gap-5 sm:grid-cols-2 lg:grid-cols-3"> ${profileIcp.map((persona, i) => renderTemplate`<div class="card reveal p-6" x-data x-intersect="$el.classList.add('reveal-visible')"${addAttribute(`--reveal-i: ${i}`, "style")}> <span class="tag-marker" style="margin:0">ideal customer</span> <h3 class="mt-4 font-display text-lg font-semibold text-op-ink">${persona.title}</h3> <div class="mt-4"> <span class="font-mono text-[0.6rem] uppercase tracking-[0.14em] text-op-muted">who</span> <p class="mt-1 text-sm leading-relaxed text-op-ink/80">${persona.who}</p> </div> <div class="mt-4"> <span class="font-mono text-[0.6rem] uppercase tracking-[0.14em] text-op-muted">behaviour</span> <p class="mt-1 text-sm leading-relaxed text-op-muted">${persona.behaviour}</p> </div> </div>`)} </div>` : null} ${pageProfile.capacity && renderTemplate`<div class="card mt-8 p-6"> <span class="font-mono text-[0.6rem] uppercase tracking-[0.14em] text-op-muted">capacity &amp; scale</span> <p class="mt-2 leading-relaxed text-op-ink/80">${pageProfile.capacity}</p> </div>`} ${profileReports.length ? renderTemplate`<div class="card mt-8 p-6"> <span class="font-mono text-[0.6rem] uppercase tracking-[0.14em] text-op-muted">dashboards &amp; reports</span> <ul class="mt-4 grid gap-2.5 sm:grid-cols-2"> ${profileReports.map((report) => renderTemplate`<li class="flex items-start gap-2.5 text-sm text-op-ink/80"> <svg class="mt-0.5 h-3.5 w-3.5 flex-shrink-0 text-op-link" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"></path> </svg> <span>${report}</span> </li>`)} </ul> </div>` : null} ${pageProfile.channels && renderTemplate`<div class="card mt-8 p-6"> <span class="font-mono text-[0.6rem] uppercase tracking-[0.14em] text-op-muted">channels &amp; loyalty</span> <p class="mt-2 leading-relaxed text-op-ink/80">${pageProfile.channels}</p> </div>`} ${pageProfile.tone && renderTemplate`<div class="mt-8 border-l-2 border-op-link pl-5"> <span class="font-mono text-[0.6rem] uppercase tracking-[0.14em] text-op-muted">marketing tone</span> <p class="mt-2 max-w-2xl italic leading-relaxed text-op-ink/80">${pageProfile.tone}</p> </div>`} </div> </section>` : null}${faqItems?.length ? renderTemplate`${renderComponent($$result3, "FAQ", $$FAQ, { "heading": pageData?.title ? `Questions about ${pageData.title}` : "", "intro": pageData?.tagline || pageData?.search_description || "", "items": faqItems })}` : null}${renderComponent($$result3, "CTA", $$CTA, { "heading": pageCta?.title, "intro": pageCta?.subtitle, "ctaLabel": pageCta?.primary_cta?.label, "ctaHref": pageCta?.primary_cta?.href, "secondaryCta": pageCta?.secondary_cta ? { label: pageCta.secondary_cta.label, href: pageCta.secondary_cta.href } : void 0 })} ` })}` : renderTemplate`<section class="py-32"><div class="container">${renderComponent($$result2, "ContentError", $$ContentError, { "label": "Product unavailable", "showHomeLink": true })}</div></section>`}${renderComponent($$result2, "Toast", $$Toast, {})} ${renderComponent($$result2, "HtmxBootstrap", $$HtmxBootstrap, {})} ` })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/products/[slug].astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/products/[slug].astro";
const $$url = "/products/[slug]";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: $$slug,
  file: $$file,
  getStaticPaths,
  url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
