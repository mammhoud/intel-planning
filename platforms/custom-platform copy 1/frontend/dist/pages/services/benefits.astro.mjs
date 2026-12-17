import { a as createComponent, r as renderComponent, b as renderTemplate } from '../../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { $ as $$BackendPage } from '../../chunks/BackendPage_BnjB2ijO.mjs';
export { renderers } from '../../renderers.mjs';

const $$Benefits = createComponent(($$result, $$props, $$slots) => {
  return renderTemplate`${renderComponent($$result, "BackendPage", $$BackendPage, { "slug": "features" })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/services/benefits.astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/services/benefits.astro";
const $$url = "/services/benefits";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
	__proto__: null,
	default: $$Benefits,
	file: $$file,
	url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
