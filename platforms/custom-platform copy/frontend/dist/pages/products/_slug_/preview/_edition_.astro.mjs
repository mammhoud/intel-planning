import { c as createAstro, a as createComponent, m as maybeRenderHead, b as renderTemplate, r as renderComponent, d as addAttribute, F as Fragment } from '../../../../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { c as cachedSiteSettings, a as cachedNavigation, b as cachedPageData, $ as $$Layout, d as fetchPageList } from '../../../../chunks/Layout_D8SAhnx1.mjs';
import { $ as $$Hero } from '../../../../chunks/Hero_r0MTxr8h.mjs';
import { $ as $$CTA } from '../../../../chunks/CTA_BHvmxtxc.mjs';
import { $ as $$Toast } from '../../../../chunks/Toast_Bt0iIehT.mjs';
import { $ as $$Breadcrumb } from '../../../../chunks/Breadcrumb_BC14uM48.mjs';
import 'clsx';
import { $ as $$HtmxBootstrap } from '../../../../chunks/HtmxBootstrap_DjKEgiYu.mjs';
export { renderers } from '../../../../renderers.mjs';

const $$Astro$1 = createAstro("https://landing.custom-platform");
const $$PreviewMock = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$1, $$props, $$slots);
  Astro2.self = $$PreviewMock;
  const { slug, edition, price, period, features = [] } = Astro2.props;
  const editionName = edition || "preview";
  return renderTemplate`${maybeRenderHead()}<div class="preview-mock" style="border:1px solid hsl(var(--op-line));border-radius:1rem;overflow:hidden;background:hsl(var(--op-surface));box-shadow:0 24px 60px -32px rgb(0 0 0 / .25);"> <div class="preview-mock__bar" style="display:flex;align-items:center;gap:.5rem;padding:.7rem 1rem;border-bottom:1px solid hsl(var(--op-line));background:hsl(var(--op-card));"> <span style="width:.55rem;height:.55rem;border-radius:999px;background:hsl(var(--op-muted) / .4);"></span> <span style="width:.55rem;height:.55rem;border-radius:999px;background:hsl(var(--op-muted) / .4);"></span> <span style="width:.55rem;height:.55rem;border-radius:999px;background:hsl(var(--op-live) / .7);"></span> <span class="preview-mock__slug" style="margin-left:.5rem;font-family:var(--font-mono);font-size:.62rem;text-transform:uppercase;letter-spacing:.14em;color:hsl(var(--op-muted));">${slug} · ${editionName}</span> </div> <div class="preview-mock__body" style="padding:1.25rem;">  <div style="max-width:24rem;margin:0 auto;border:1px solid hsl(var(--op-line));border-radius:.75rem;background:hsl(var(--op-paper));padding:1.25rem;"> <p class="tag-marker" style="margin-bottom:.5rem;">${slug} · ${editionName}</p> <div style="display:flex;align-items:baseline;gap:.4rem;margin-bottom:1rem;"> ${price ? renderTemplate`<span style="font-family:var(--font-mono);font-size:1.6rem;font-weight:600;color:hsl(var(--op-ink));">${price}</span>` : null} ${period && renderTemplate`<span style="font-family:var(--font-mono);font-size:.65rem;text-transform:uppercase;color:hsl(var(--op-muted));">${period}</span>`} </div> ${features.length > 0 && renderTemplate`<ul style="list-style:none;margin:0;padding:.75rem 0 0;border-top:1px solid hsl(var(--op-line));display:flex;flex-direction:column;gap:.4rem;"> ${features.slice(0, 5).map((f) => renderTemplate`<li style="display:flex;align-items:flex-start;gap:.5rem;font-size:.78rem;color:hsl(var(--op-text) / .8);"> <svg style="margin-top:.1rem;flex-shrink:0;color:hsl(var(--op-link));" width="12" height="12" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"></path></svg> ${f} </li>`)} </ul>`} </div> </div> </div>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/PreviewMock.astro", void 0);

function contentSlug(value) {
  return value.normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
}

const $$Astro = createAstro("https://landing.custom-platform");
async function getStaticPaths() {
  let list;
  try {
    list = await fetchPageList();
  } catch {
    return [];
  }
  const productSlugs = list.pages.filter((p) => p.type === "ProductPage").map((p) => p.slug);
  const paths = [];
  for (const slug of productSlugs) {
    try {
      const pageData = await cachedPageData(slug);
      const editions = pageData?.editions || [];
      for (const ed of editions) {
        const editionName = contentSlug(String(ed.name || ""));
        if (editionName) {
          paths.push({ params: { slug, edition: editionName } });
        }
      }
    } catch {
    }
  }
  return paths;
}
const $$edition = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$edition;
  const { slug, edition } = Astro2.params;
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
  const pageEditions = pageData?.editions || [];
  const editionData = pageEditions.find(
    (e) => contentSlug(String(e.name || "")) === edition
  );
  const otherEditions = pageEditions.filter(
    (e) => contentSlug(String(e.name || "")) !== edition
  );
  const editionName = editionData ? String(editionData.name || edition) : edition;
  return renderTemplate`${renderComponent($$result, "Layout", $$Layout, { "title": `${editionName} \xB7 ${pageData?.title || slug}`, "description": editionData?.tagline || `${editionName} edition of ${pageData?.title || slug}`, "navItems": navData?.nav_items, "siteSettings": siteSettings, "pageData": pageData, "pageSlug": slug }, { "default": async ($$result2) => renderTemplate`
noindex
>
${renderComponent($$result2, "Breadcrumb", $$Breadcrumb, { "items": [
    { label: "Home", href: "/" },
    { label: "Awards", href: "/products/" },
    { label: pageData?.title || slug, href: `/products/${slug}` }
  ], "current": editionName })} ${renderComponent($$result2, "Hero", $$Hero, { "eyebrow": `edition preview \xB7 ${pageData?.title || slug}`, "heading": editionName, "accent": "", "intro": editionData?.tagline || "", "primaryCta": editionData?.cta_label ? { label: editionData.cta_label, href: editionData.cta_href || "/contact/" } : { label: "Back to product", href: `/products/${slug}` }, "status": "200 OK \xB7 edition preview" })} ${editionData ? renderTemplate`${maybeRenderHead()}<section class="doc-sheet bg-op-paper py-12 md:py-16"> <div class="container-fusion">  <div class="mb-10 max-w-3xl"> <p class="mb-3 font-mono text-[0.62rem] uppercase tracking-[0.14em] text-op-muted">live preview</p> ${renderComponent($$result2, "PreviewMock", $$PreviewMock, { "slug": slug || "", "edition": editionName, "price": String(editionData.price || ""), "period": String(editionData.period || ""), "features": editionData.features || [] })} </div> ${Array.isArray(editionData.preview_images) && editionData.preview_images.length > 0 && renderTemplate`<section class="mb-10" aria-labelledby="preview-gallery-title"> <div class="mb-5 max-w-2xl"> <p class="tag-marker mb-2">inside the edition</p> <h2 id="preview-gallery-title" class="font-display text-2xl font-bold tracking-tight text-op-ink">A closer look</h2> </div> <div class="grid gap-5 md:grid-cols-2"> ${editionData.preview_images.map((image, i) => renderTemplate`<figure class="preview-gallery__item card reveal overflow-hidden bg-op-card"${addAttribute(`--reveal-i: ${i}`, "style")} x-data x-intersect.once="$el.classList.add(&quot;reveal-visible&quot;)"> <div class="preview-gallery__media"> ${image.kind === "video" ? renderTemplate`${renderComponent($$result2, "Fragment", Fragment, {}, { "default": async ($$result3) => renderTemplate` <video${addAttribute(image.url, "src")}${addAttribute(image.poster, "poster")} controls muted playsinline preload="metadata"${addAttribute(image.alt || image.label || `${editionName} preview video`, "aria-label")} class="block aspect-[16/10] w-full object-cover object-top" onerror="this.hidden=true;this.nextElementSibling.hidden=false;">
Your browser cannot play this video.
</video> <p hidden class="preview-media-fallback p-5 text-sm text-op-muted" role="status">Video preview unavailable. <a${addAttribute(image.url, "href")}>Open the recording</a>.</p> ` })}` : renderTemplate`${renderComponent($$result2, "Fragment", Fragment, {}, { "default": async ($$result3) => renderTemplate` <img${addAttribute(image.url, "src")}${addAttribute(image.alt || image.label || `${editionName} preview`, "alt")} loading="lazy" decoding="async" class="block aspect-[16/10] w-full object-cover object-top" onerror="this.hidden=true;this.nextElementSibling.hidden=false;"> <p hidden class="preview-media-fallback p-5 text-sm text-op-muted" role="status">Preview unavailable. <a${addAttribute(image.url, "href")}>Open this capture</a>.</p> ` })}`} </div> ${image.label && renderTemplate`<figcaption class="border-t border-op-line px-4 py-3 font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-muted">${image.label}</figcaption>`} </figure>`)} </div> </section>`} ${pageData?.version && renderTemplate`<p class="mb-5 font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-muted">${pageData.version}</p>`} <div class="card max-w-lg p-6 sm:p-8"> <div class="mb-6 flex flex-wrap items-baseline gap-2"> ${editionData.offer_old_price && renderTemplate`<span class="offer-old-price">${editionData.offer_old_price}</span>`} <span class="font-mono text-[2rem] font-semibold tracking-tight text-op-ink">${editionData.price || "Free"}</span> ${editionData.period && renderTemplate`<span class="font-mono text-xs uppercase tracking-wider text-op-muted">${editionData.period}</span>`} ${editionData.offer_label && renderTemplate`<span class="badge-offer self-center">${editionData.offer_label}</span>`} </div> ${editionData.features?.length > 0 && renderTemplate`<ul class="mb-6 space-y-2.5 border-t border-op-line pt-6 text-sm"> ${editionData.features.map((f) => renderTemplate`<li class="flex items-start gap-2.5"> <svg class="mt-0.5 h-3.5 w-3.5 flex-shrink-0 text-op-link" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"></path> </svg> <span class="text-op-ink/80">${f}</span> </li>`)} </ul>`} ${editionData.cta_label && renderTemplate`<a${addAttribute(editionData.cta_href || "/contact/", "href")} class="btn-primary w-full sm:w-auto"> ${editionData.cta_label} </a>`} </div> ${otherEditions.length > 0 && renderTemplate`<div class="mt-8"> <p class="mb-3 text-xs font-medium uppercase tracking-wider text-op-muted">Other editions of ${pageData?.title || slug}</p> <div class="flex flex-wrap gap-2"> ${otherEditions.map((ed) => {
    const edSlug = contentSlug(String(ed.name || ""));
    return renderTemplate`<a${addAttribute(`/products/${slug}/preview/${edSlug}/`, "href")} class="inline-flex items-center rounded-full border border-op-line bg-op-card px-3 py-1.5 text-sm text-op-ink transition-colors hover:border-op-link/40 hover:text-op-link"> ${ed.name} </a>`;
  })} </div> </div>`} <div class="mt-10"> <a${addAttribute(`/products/${slug}/`, "href")} class="font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-link transition-colors hover:text-op-ink">
← Back to ${pageData?.title || slug} </a> </div> </div> </section>` : renderTemplate`<section class="doc-sheet bg-op-paper py-20"> <div class="container-fusion text-center"> <h2 class="font-display text-xl font-bold text-op-ink">Edition not found</h2> <p class="mt-2 text-op-muted">The edition "${edition}" does not exist on ${pageData?.title || slug}.</p> <a${addAttribute(`/products/${slug}/`, "href")} class="btn-primary mt-6 inline-block">Back to product</a> </div> </section>`}${renderComponent($$result2, "CTA", $$CTA, { "heading": "Explore the full product line", "ctaLabel": "All products", "ctaHref": "/products/" })} ${renderComponent($$result2, "Toast", $$Toast, {})} ${renderComponent($$result2, "HtmxBootstrap", $$HtmxBootstrap, {})} ` })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/products/[slug]/preview/[edition].astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/products/[slug]/preview/[edition].astro";
const $$url = "/products/[slug]/preview/[edition]";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: $$edition,
  file: $$file,
  getStaticPaths,
  url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
