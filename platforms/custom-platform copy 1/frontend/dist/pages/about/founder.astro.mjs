import { a as createComponent, r as renderComponent, b as renderTemplate } from '../../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { $ as $$BackendPage } from '../../chunks/BackendPage_BnjB2ijO.mjs';
export { renderers } from '../../renderers.mjs';

const $$Founder = createComponent(($$result, $$props, $$slots) => {
  return renderTemplate`${renderComponent($$result, "BackendPage", $$BackendPage, { "slug": "founder" })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/about/founder.astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/about/founder.astro";
const $$url = "/about/founder";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
	__proto__: null,
	default: $$Founder,
	file: $$file,
	url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
