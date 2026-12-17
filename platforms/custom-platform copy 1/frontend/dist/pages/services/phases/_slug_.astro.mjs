import { c as createAstro, a as createComponent, r as renderComponent, b as renderTemplate } from '../../../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { d as fetchPageList } from '../../../chunks/Layout_D8SAhnx1.mjs';
import { $ as $$BackendPage } from '../../../chunks/BackendPage_BnjB2ijO.mjs';
export { renderers } from '../../../renderers.mjs';

const $$Astro = createAstro("https://landing.custom-platform");
async function getStaticPaths() {
  try {
    const list = await fetchPageList();
    return list.pages.filter((page) => page.type === "PhasePage").map((page) => ({ params: { slug: page.slug } }));
  } catch {
    return [];
  }
}
const $$slug = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$slug;
  const { slug } = Astro2.params;
  return renderTemplate`${renderComponent($$result, "BackendPage", $$BackendPage, { "slug": slug })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/services/phases/[slug].astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/services/phases/[slug].astro";
const $$url = "/services/phases/[slug]";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: $$slug,
  file: $$file,
  getStaticPaths,
  url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
