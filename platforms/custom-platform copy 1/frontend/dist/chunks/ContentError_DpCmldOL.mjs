import { c as createAstro, a as createComponent, m as maybeRenderHead, d as addAttribute, b as renderTemplate } from './astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import 'clsx';

const $$Astro = createAstro("https://landing.custom-platform");
const $$ContentError = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$ContentError;
  const { label = "Content not available", showHomeLink = true, class: className = "" } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<div${addAttribute(`py-14 ${className}`.trim(), "class")}> <div class="container-fusion"> <div class="mx-auto max-w-xl text-center"> <p class="tag-marker mb-5">unavailable</p> <div class="mb-4 font-mono text-5xl font-semibold tracking-tight text-op-link md:text-6xl">503</div> <h2 class="mb-4 font-display text-2xl font-bold tracking-tight text-op-ink"> ${label} </h2> <p class="mb-8 text-op-muted">
This content is currently unavailable. The backend may be down or the
        requested data could not be loaded. Please try again later.
</p> <div class="flex flex-col justify-center gap-3 sm:flex-row"> ${showHomeLink && renderTemplate`<a href="/" class="btn-secondary !px-7 !py-3">Back to Home</a>`} <a href="/contact/" class="btn-primary !px-7 !py-3">Contact Support</a> </div> </div> </div> </div>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/ContentError.astro", void 0);

export { $$ContentError as $ };
