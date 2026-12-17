import { c as createAstro, a as createComponent } from '../../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import 'clsx';
export { renderers } from '../../renderers.mjs';

const $$Astro = createAstro("https://landing.custom-platform");
const $$ForgePos = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$ForgePos;
  return Astro2.redirect("/products/", 301);
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/products/forge-pos.astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/products/forge-pos.astro";
const $$url = "/products/forge-pos";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
	__proto__: null,
	default: $$ForgePos,
	file: $$file,
	url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
