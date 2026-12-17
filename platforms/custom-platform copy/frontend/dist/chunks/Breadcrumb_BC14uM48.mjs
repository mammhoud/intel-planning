import { c as createAstro, a as createComponent, m as maybeRenderHead, d as addAttribute, b as renderTemplate } from './astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import 'clsx';

const $$Astro = createAstro("https://landing.custom-platform");
const $$Breadcrumb = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$Breadcrumb;
  const { items, current, class: cls } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<nav aria-label="Breadcrumb"${addAttribute(["site-breadcrumb", cls], "class:list")} data-fusion-component="breadcrumb"> <ol class="site-breadcrumb__list" itemscope itemtype="https://schema.org/BreadcrumbList"> ${items.map((item, i) => {
    const isLast = i === items.length - 1 && !current;
    return renderTemplate`<li${addAttribute(["site-breadcrumb__item", isLast && "site-breadcrumb__item--current"], "class:list")} itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem"> <meta itemprop="position"${addAttribute(String(i + 1), "content")}> ${isLast ? renderTemplate`<span itemprop="name" aria-current="page">${item.label}</span>` : renderTemplate`<a${addAttribute(item.href, "href")} class="site-breadcrumb__link" itemprop="item"><span itemprop="name">${item.label}</span></a>`} ${!isLast && renderTemplate`<span class="site-breadcrumb__separator" aria-hidden="true">/</span>`} </li>`;
  })} ${current && renderTemplate`<li class="site-breadcrumb__item site-breadcrumb__item--current" itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem" aria-current="page"><meta itemprop="position"${addAttribute(String(items.length + 1), "content")}><span itemprop="name">${current}</span></li>`} </ol> </nav>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/Breadcrumb.astro", void 0);

export { $$Breadcrumb as $ };
