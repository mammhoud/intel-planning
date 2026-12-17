import { c as createAstro, a as createComponent, r as renderComponent, b as renderTemplate } from '../../../../../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { d as fetchPageList, b as cachedPageData } from '../../../../../chunks/Layout_D8SAhnx1.mjs';
import { $ as $$BackendPage } from '../../../../../chunks/BackendPage_BnjB2ijO.mjs';
export { renderers } from '../../../../../renderers.mjs';

const $$Astro = createAstro("https://landing.custom-platform");
async function getStaticPaths() {
  let list;
  try {
    list = await fetchPageList();
  } catch {
    return [];
  }
  const promptPages = list.pages.filter((page) => page.type === "PromptPage");
  const paths = [];
  for (const prompt of promptPages) {
    try {
      const promptData = await cachedPageData(prompt.slug);
      const phase = promptData.phase;
      if (phase?.slug) paths.push({ params: { slug: phase.slug, prompt_slug: prompt.slug } });
    } catch {
    }
  }
  return paths;
}
const $$promptSlug = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$promptSlug;
  const { prompt_slug: promptSlug } = Astro2.params;
  return renderTemplate`${renderComponent($$result, "BackendPage", $$BackendPage, { "slug": promptSlug })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/services/phases/[slug]/prompts/[prompt_slug].astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/services/phases/[slug]/prompts/[prompt_slug].astro";
const $$url = "/services/phases/[slug]/prompts/[prompt_slug]";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: $$promptSlug,
  file: $$file,
  getStaticPaths,
  url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
