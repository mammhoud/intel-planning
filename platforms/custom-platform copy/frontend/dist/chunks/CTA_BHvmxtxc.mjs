import { c as createAstro, a as createComponent, m as maybeRenderHead, d as addAttribute, b as renderTemplate } from './astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import 'clsx';

const $$Astro = createAstro("https://landing.custom-platform");
const $$CTA = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$CTA;
  const {
    heading = "Ship the document, not the app",
    intro = "One HTTP response, finished HTML. Start building on Custom Platforms today. No framework to learn, no bundle to wait for.",
    ctaLabel = "View on GitHub",
    ctaHref = "https://github.com/mammhoud",
    secondaryCta = { label: "Get in touch", href: "/contact/" }
  } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<section id="cta" class="cta"> <div class="cta__inner"> <div class="cta__content"> <h2 class="cta__heading">${heading}</h2> <p class="cta__intro">${intro}</p> <div class="cta__actions"> <a${addAttribute(ctaHref, "href")} class="btn-primary !px-8 !py-3.5 text-base"> ${ctaLabel} </a> <a${addAttribute(secondaryCta.href, "href")} class="btn !px-8 !py-3.5 text-base text-[#f0eee8] ring-1 ring-inset ring-[#f0eee8]/40 hover:bg-[#f0eee8]/5"> ${secondaryCta.label} </a> </div> <p class="cta__status"> <span class="status-line !text-[#b0aba0]"><span class="dot" aria-hidden="true"></span>ready when you are · text/html</span> </p> </div> </div> </section>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/blocks/CTA.astro", void 0);

export { $$CTA as $ };
