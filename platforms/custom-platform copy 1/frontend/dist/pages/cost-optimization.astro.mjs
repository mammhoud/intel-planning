import { c as createAstro, a as createComponent } from '../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import 'clsx';
export { renderers } from '../renderers.mjs';

const $$Astro = createAstro("https://landing.custom-platform");
const $$CostOptimization = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$CostOptimization;
  return Astro2.redirect("/services/", 301);
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/cost-optimization.astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/cost-optimization.astro";
const $$url = "/cost-optimization";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
	__proto__: null,
	default: $$CostOptimization,
	file: $$file,
	url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
