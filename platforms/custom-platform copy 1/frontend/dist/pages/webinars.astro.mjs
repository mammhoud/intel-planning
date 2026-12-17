import { c as createAstro, a as createComponent, r as renderComponent, b as renderTemplate, m as maybeRenderHead, d as addAttribute, u as unescapeHTML } from '../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { c as cachedSiteSettings, a as cachedNavigation, j as fetchCourseList, b as cachedPageData, $ as $$Layout } from '../chunks/Layout_D8SAhnx1.mjs';
import { $ as $$Hero } from '../chunks/Hero_r0MTxr8h.mjs';
import { $ as $$CTA } from '../chunks/CTA_BHvmxtxc.mjs';
import { $ as $$ContentError } from '../chunks/ContentError_DpCmldOL.mjs';
import { $ as $$HtmxBootstrap } from '../chunks/HtmxBootstrap_DjKEgiYu.mjs';
export { renderers } from '../renderers.mjs';

const $$Astro = createAstro("https://landing.custom-platform");
const $$Index = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$Index;
  const SLUG = "webinars";
  let siteSettings;
  let navData;
  let catalog;
  let pageData;
  try {
    [siteSettings, navData, catalog, pageData] = await Promise.all([
      cachedSiteSettings(),
      cachedNavigation(Astro2.url.pathname),
      fetchCourseList(),
      cachedPageData(SLUG)
    ]);
  } catch {
  }
  const pageHero = pageData?.hero;
  const pageCta = pageData?.cta;
  const cards = pageData?.features?.map((f) => ({
    marker: String(f.icon || ""),
    title: String(f.title || ""),
    description: String(f.description || "")
  })) ?? [];
  const bodyHtml = String(pageData?.body || "");
  const sessions = catalog?.data ?? [];
  const totalSessions = catalog?.pagination.total ?? sessions.length;
  const formatDifficulty = (value) => value.replace(/\b\w/g, (char) => char.toUpperCase());
  const formatDuration = (value) => value.toFixed(1);
  return renderTemplate`${renderComponent($$result, "Layout", $$Layout, { "title": pageData?.title || "Webinars", "description": pageData?.search_description || "Webinar library.", "navItems": navData?.nav_items, "siteSettings": siteSettings, "pageSlug": SLUG }, { "default": async ($$result2) => renderTemplate`${pageHero ? renderTemplate`${renderComponent($$result2, "Hero", $$Hero, { "eyebrow": pageHero.badge, "heading": pageHero.title, "accent": pageHero.accent, "intro": pageHero.subtitle, "primaryCta": pageHero.primary_cta ? { label: pageHero.primary_cta.label, href: pageHero.primary_cta.href } : void 0, "secondaryCta": pageHero.secondary_cta ? { label: pageHero.secondary_cta.label, href: pageHero.secondary_cta.href } : void 0, "status": `${totalSessions} live and on-demand webinars` })}` : null}${maybeRenderHead()}<section id="catalog" class="doc-sheet bg-op-surface py-20 md:py-24"> <div class="container-fusion"> <div class="mx-auto mb-12 max-w-2xl text-center"> <p class="tag-marker mb-4">the library</p> <h2 class="mb-4 font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">Every session in the webinar library</h2> <p class="text-op-muted">Live sessions and their replays, on the stack this site runs on. Shorter than a course and deeper than a video: one host, one question, and the recording afterwards.</p> </div> ${sessions.length ? renderTemplate`<div class="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3"> ${sessions.map((session, index) => renderTemplate`<a${addAttribute(`/webinars/${session.slug}/`, "href")} class="listing-card listing-card--session group reveal" x-data x-intersect="$el.classList.add('reveal-visible')"${addAttribute(`--reveal-i: ${index}`, "style")}> <div class="listing-card__badge"> <span class="badge-primary">${formatDifficulty(session.difficulty)}</span> ${session.is_featured && renderTemplate`<span class="font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-link">featured</span>`} </div> <h3 class="listing-card__title mb-3 text-xl leading-tight">${session.title}</h3> <p class="listing-card__desc mb-6 text-sm">${session.short_description}</p> <div class="listing-card__meta"> <span>${formatDuration(session.duration)} hours</span> <span class="text-op-link">View webinar →</span> </div> </a>`)} </div>` : renderTemplate`${renderComponent($$result2, "ContentError", $$ContentError, { "label": "No sessions scheduled yet \u2014 the next webinar opens soon" })}`} </div> </section> ${cards.length || bodyHtml ? renderTemplate`<section class="doc-sheet bg-op-card py-20 md:py-28"> <div class="container-fusion"> ${cards.length ? renderTemplate`<div${addAttribute(`grid gap-5 ${cards.length === 4 ? "md:grid-cols-2 lg:grid-cols-4" : "md:grid-cols-3"}`, "class")}> ${cards.map((card) => renderTemplate`<article class="card p-6"> ${card.marker && renderTemplate`<p class="tag-marker mb-4">${card.marker}</p>`} <h2 class="font-display text-xl font-semibold text-op-ink">${card.title}</h2> ${card.description && renderTemplate`<p class="mt-3 text-sm leading-relaxed text-op-muted">${card.description}</p>`} </article>`)} </div>` : null} ${bodyHtml && renderTemplate`<div class="service-body">${unescapeHTML(bodyHtml)}</div>`} </div> </section>` : null}${pageCta ? renderTemplate`${renderComponent($$result2, "CTA", $$CTA, { "heading": pageCta.title, "intro": pageCta.subtitle, "ctaLabel": pageCta.primary_cta?.label, "ctaHref": pageCta.primary_cta?.href, "secondaryCta": pageCta.secondary_cta ? { label: pageCta.secondary_cta.label, href: pageCta.secondary_cta.href } : void 0 })}` : null}${renderComponent($$result2, "HtmxBootstrap", $$HtmxBootstrap, {})} ` })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/webinars/index.astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/webinars/index.astro";
const $$url = "/webinars";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: $$Index,
  file: $$file,
  url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
