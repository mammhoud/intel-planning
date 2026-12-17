import { c as createAstro, a as createComponent, r as renderComponent, b as renderTemplate, F as Fragment, u as unescapeHTML } from './astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { c as cachedSiteSettings, a as cachedNavigation, b as cachedPageData, h as cachedFragment, $ as $$Layout } from './Layout_D8SAhnx1.mjs';

const $$Astro = createAstro("https://landing.custom-platform");
const $$BackendPage = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$BackendPage;
  const { slug, embed } = Astro2.props;
  const [siteSettings, navData, pageData, fragmentHtml] = await Promise.all([
    cachedSiteSettings(),
    cachedNavigation(Astro2.url.pathname),
    cachedPageData(slug),
    cachedFragment(slug, void 0, embed ? { embed } : {})
  ]);
  return renderTemplate`${renderComponent($$result, "Layout", $$Layout, { "title": pageData?.title, "description": pageData?.search_description, "navItems": navData?.nav_items, "siteSettings": siteSettings, "pageData": pageData, "pageSlug": slug }, { "default": async ($$result2) => renderTemplate` ${renderComponent($$result2, "Fragment", Fragment, {}, { "default": async ($$result3) => renderTemplate`${unescapeHTML(fragmentHtml)}` })} ` })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/BackendPage.astro", void 0);

export { $$BackendPage as $ };
