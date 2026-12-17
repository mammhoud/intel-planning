import { c as createAstro, a as createComponent, r as renderComponent, b as renderTemplate } from '../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { $ as $$BackendPage } from '../chunks/BackendPage_BnjB2ijO.mjs';
export { renderers } from '../renderers.mjs';

const $$Astro = createAstro("https://landing.custom-platform");
const $$Brand = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$Brand;
  return renderTemplate`${renderComponent($$result, "BackendPage", $$BackendPage, { "slug": "brand" })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/brand.astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/brand.astro";
const $$url = "/brand";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
	__proto__: null,
	default: $$Brand,
	file: $$file,
	url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
