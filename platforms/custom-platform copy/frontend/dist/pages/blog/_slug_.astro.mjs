import { c as createAstro, a as createComponent, m as maybeRenderHead, d as addAttribute, b as renderTemplate, r as renderComponent, u as unescapeHTML } from '../../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { c as cachedSiteSettings, a as cachedNavigation, b as cachedPageData, d as fetchPageList, $ as $$Layout } from '../../chunks/Layout_D8SAhnx1.mjs';
import { $ as $$Hero } from '../../chunks/Hero_r0MTxr8h.mjs';
import { $ as $$CTA } from '../../chunks/CTA_BHvmxtxc.mjs';
import { $ as $$Breadcrumb } from '../../chunks/Breadcrumb_BC14uM48.mjs';
import { $ as $$ContentError } from '../../chunks/ContentError_DpCmldOL.mjs';
import { $ as $$HtmxBootstrap } from '../../chunks/HtmxBootstrap_DjKEgiYu.mjs';
import { $ as $$Toast } from '../../chunks/Toast_Bt0iIehT.mjs';
import 'clsx';
export { renderers } from '../../renderers.mjs';

const $$Astro$1 = createAstro("https://landing.custom-platform");
const $$ShareButtons = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$1, $$props, $$slots);
  Astro2.self = $$ShareButtons;
  const {
    url,
    title = "",
    text = "",
    platforms = ["twitter", "linkedin", "copy"]
  } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<div x-data="{
    copied: false,
    async share(platform) {
      if (platform === 'copy') {
        await navigator.clipboard.writeText(this.shareUrl);
        this.copied = true;
        setTimeout(() => this.copied = false, 2000);
        return;
      }
      if (platform === 'native') {
        try {
          await navigator.share({ title: this.shareTitle, text: this.shareText, url: this.shareUrl });
        } catch {}
        return;
      }
      const urls = {
        twitter: \`https://twitter.com/intent/tweet?url=\${this.encodedUrl}&text=\${this.encodedTitle}\`,
        linkedin: \`https://linkedin.com/sharing/share-offsite/?url=\${this.encodedUrl}\`,
        facebook: \`https://facebook.com/sharer/sharer.php?u=\${this.encodedUrl}\`,
        email: \`mailto:?subject=\${this.encodedTitle}&body=\${this.encodedText}%0A%0A\${this.encodedUrl}\`,
      };
      window.open(urls[platform], '_blank', 'noopener,noreferrer,width=600,height=400');
    },
    get shareUrl() { return '\${shareUrl}' || window.location.href; },
    get shareTitle() { return '\${title}' || document.title; },
    get shareText() { return '\${text}'; },
    get encodedUrl() { return encodeURIComponent(this.shareUrl); },
    get encodedTitle() { return encodeURIComponent(this.shareTitle); },
    get encodedText() { return encodeURIComponent(this.shareText); },
  }" class="flex flex-wrap items-center gap-2"> <span class="mr-1 font-mono text-[0.65rem] uppercase tracking-[0.12em] text-op-muted">Share</span> ${platforms.map((platform) => renderTemplate`<button type="button"${addAttribute(`share('${platform}')`, "@click")} class="flex h-8 w-8 items-center justify-center rounded-md text-op-muted transition-colors hover:bg-op-line/40 hover:text-op-ink"${addAttribute(`Share on ${platform}`, "aria-label")}> ${platform === "copy" && renderTemplate`<svg x-show="!copied" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M8 5H6a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2v-1M8 5a2 2 0 002 2h2a2 2 0 002-2M8 5a2 2 0 012-2h2a2 2 0 012 2m0 0h2a2 2 0 012 2v3m2 4H10m0 0l3-3m-3 3l3 3"></path> </svg>`} ${platform === "copy" && renderTemplate`<svg x-show="copied" x-cloak class="h-4 w-4 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"></path> </svg>`} ${platform === "twitter" && renderTemplate`<svg class="h-4 w-4" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"></path></svg>`} ${platform === "linkedin" && renderTemplate`<svg class="h-4 w-4" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 01-2.063-2.065 2.064 2.064 0 112.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"></path></svg>`} ${platform === "email" && renderTemplate`<svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path></svg>`} </button>`)}  <button type="button" @click="share('native')" class="flex h-8 w-8 items-center justify-center rounded-md text-op-muted transition-colors hover:bg-op-line/40 hover:text-op-ink sm:hidden" aria-label="Share"> <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.368 2.684 3 3 0 00-5.368-2.684z"></path> </svg> </button> </div>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/ShareButtons.astro", void 0);

var __freeze = Object.freeze;
var __defProp = Object.defineProperty;
var __template = (cooked, raw) => __freeze(__defProp(cooked, "raw", { value: __freeze(raw || cooked.slice()) }));
var _a;
const $$Astro = createAstro("https://landing.custom-platform");
async function getStaticPaths() {
  try {
    const list = await fetchPageList();
    const slugs = list.pages.filter((p) => p.type === "BlogPostPage").map((p) => p.slug);
    return slugs.map((slug) => ({ params: { slug } }));
  } catch {
    return [];
  }
}
const $$slug = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$slug;
  const { slug } = Astro2.params;
  let siteSettings;
  let navData;
  let pageData;
  try {
    [siteSettings, navData, pageData] = await Promise.all([
      cachedSiteSettings(),
      cachedNavigation(Astro2.url.pathname),
      cachedPageData(slug)
    ]);
  } catch {
  }
  const pageHero = pageData?.hero;
  const pageCta = pageData?.cta;
  const body = String(pageData?.body || "");
  const category = String(pageData?.category || "");
  const readTime = String(pageData?.read_time || "");
  const postDate = String(pageData?.post_date || "");
  const excerpt = String(pageData?.excerpt || "");
  const heroScreenshot = String(pageData?.hero_screenshot_url || "");
  const variants = pageData?.variants ?? [];
  const snippets = pageData?.snippets ?? [];
  const canonicalUrl = new URL(Astro2.url.pathname, Astro2.site ?? Astro2.url.origin).toString();
  let relatedPosts = [];
  try {
    const list = await fetchPageList();
    relatedPosts = list.pages.filter((post) => post.type === "BlogPostPage" && post.slug !== slug).slice(0, 3).map((post) => ({ title: post.title, slug: post.slug }));
  } catch {
  }
  return renderTemplate`${renderComponent($$result, "Layout", $$Layout, { "title": pageData?.title || "Blog post", "description": excerpt || pageData?.search_description || "A custom-platform blog post on the AHA stack.", "navItems": navData?.nav_items, "siteSettings": siteSettings, "pageData": pageData, "pageSlug": slug }, { "default": async ($$result2) => renderTemplate(_a || (_a = __template([" ", '<div id="reading-progress" class="fixed inset-x-0 top-0 z-[60] h-1" aria-hidden="true"> <div id="reading-progress-bar" class="h-full w-0 bg-op-link transition-[width] duration-150"></div> </div> ', " ", " ", "", "", "", " ", " ", " <script>\n    (() => {\n      const article = document.querySelector('article .prose-fusion');\n      const toc = document.getElementById('post-toc');\n      const list = toc?.querySelector('ol');\n      if (article && toc && list) {\n        const headings = [...article.querySelectorAll('h2, h3')];\n        headings.forEach((heading, index) => {\n          if (!heading.id) heading.id = `section-${index + 1}`;\n          const item = document.createElement('li');\n          if (heading.tagName === 'H3') item.className = 'pl-4';\n          const link = document.createElement('a');\n          link.href = `#${heading.id}`;\n          link.textContent = heading.textContent;\n          link.className = 'text-op-muted hover:text-op-link';\n          item.appendChild(link);\n          list.appendChild(item);\n        });\n        if (headings.length) toc.hidden = false;\n      }\n\n      const bar = document.getElementById('reading-progress-bar');\n      if (!bar) return;\n      const update = () => {\n        const max = document.documentElement.scrollHeight - window.innerHeight;\n        const pct = max > 0 ? Math.min(100, Math.max(0, (window.scrollY / max) * 100)) : 0;\n        bar.style.width = `${pct}%`;\n      };\n      update();\n      window.addEventListener('scroll', update, { passive: true });\n      window.addEventListener('resize', update);\n    })();\n\n    document.querySelectorAll('[data-preview-toggle]').forEach((button) => {\n      button.addEventListener('click', () => {\n        const card = button.closest('[data-snippet-preview]');\n        const code = card?.querySelector('[data-preview-code]');\n        const pane = card?.querySelector('[data-preview-pane]');\n        if (!card || !code || !pane) return;\n        const showingPreview = !pane.hidden;\n        pane.hidden = showingPreview;\n        code.hidden = !showingPreview;\n        button.setAttribute('aria-expanded', String(!showingPreview));\n        button.textContent = showingPreview ? 'Render preview' : 'Show code';\n      });\n    });\n  <\/script> "], [" ", '<div id="reading-progress" class="fixed inset-x-0 top-0 z-[60] h-1" aria-hidden="true"> <div id="reading-progress-bar" class="h-full w-0 bg-op-link transition-[width] duration-150"></div> </div> ', " ", " ", "", "", "", " ", " ", " <script>\n    (() => {\n      const article = document.querySelector('article .prose-fusion');\n      const toc = document.getElementById('post-toc');\n      const list = toc?.querySelector('ol');\n      if (article && toc && list) {\n        const headings = [...article.querySelectorAll('h2, h3')];\n        headings.forEach((heading, index) => {\n          if (!heading.id) heading.id = \\`section-\\${index + 1}\\`;\n          const item = document.createElement('li');\n          if (heading.tagName === 'H3') item.className = 'pl-4';\n          const link = document.createElement('a');\n          link.href = \\`#\\${heading.id}\\`;\n          link.textContent = heading.textContent;\n          link.className = 'text-op-muted hover:text-op-link';\n          item.appendChild(link);\n          list.appendChild(item);\n        });\n        if (headings.length) toc.hidden = false;\n      }\n\n      const bar = document.getElementById('reading-progress-bar');\n      if (!bar) return;\n      const update = () => {\n        const max = document.documentElement.scrollHeight - window.innerHeight;\n        const pct = max > 0 ? Math.min(100, Math.max(0, (window.scrollY / max) * 100)) : 0;\n        bar.style.width = \\`\\${pct}%\\`;\n      };\n      update();\n      window.addEventListener('scroll', update, { passive: true });\n      window.addEventListener('resize', update);\n    })();\n\n    document.querySelectorAll('[data-preview-toggle]').forEach((button) => {\n      button.addEventListener('click', () => {\n        const card = button.closest('[data-snippet-preview]');\n        const code = card?.querySelector('[data-preview-code]');\n        const pane = card?.querySelector('[data-preview-pane]');\n        if (!card || !code || !pane) return;\n        const showingPreview = !pane.hidden;\n        pane.hidden = showingPreview;\n        code.hidden = !showingPreview;\n        button.setAttribute('aria-expanded', String(!showingPreview));\n        button.textContent = showingPreview ? 'Render preview' : 'Show code';\n      });\n    });\n  <\/script> "])), maybeRenderHead(), renderComponent($$result2, "Breadcrumb", $$Breadcrumb, { "items": [{ label: "Home", href: "/" }, { label: "Blog", href: "/blog/" }], "current": pageData?.title || "Blog post" }), renderComponent($$result2, "Hero", $$Hero, { "eyebrow": category || "insights \xB7 server-first rendering", "heading": pageHero?.title || pageData?.title || "Blog post", "accent": "", "intro": pageHero?.subtitle || excerpt, "primaryCta": pageHero?.primary_cta ? { label: pageHero.primary_cta.label, href: pageHero.primary_cta.href } : { label: "\u2190 All posts", href: "/blog" }, "secondaryCta": pageHero?.secondary_cta ? { label: pageHero.secondary_cta.label, href: pageHero.secondary_cta.href } : { label: "Contact us", href: "/contact/" }, "status": `200 OK \xB7 ${readTime || "text/html"}${postDate ? ` \xB7 ${postDate}` : ""} \xB7 one document` }), heroScreenshot && renderTemplate`<section class="container-fusion" style="padding-top:2rem"> <div class="max-w-4xl"> <img${addAttribute(heroScreenshot, "src")}${addAttribute(`${pageData?.title || "Post"} screenshot`, "alt")} loading="lazy" class="block w-full rounded-2xl border border-op-line shadow-[0_20px_60px_-30px_rgba(0,0,0,0.35)]"> </div> </section>`, body ? renderTemplate`<article class="doc-sheet bg-op-paper py-16 md:py-20"> <div class="container-fusion"> <div class="mx-auto max-w-2xl"> <div class="mb-10 flex flex-wrap items-center gap-2 font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-muted"> ${category && renderTemplate`<span class="text-op-link">${category}</span>`} ${readTime && renderTemplate`<span>${readTime}</span>`} ${postDate && renderTemplate`<time${addAttribute(postDate, "datetime")}>${postDate}</time>`} <a href="/blog" class="ml-auto text-op-link no-underline hover:text-op-link-dark">← All posts</a> </div> <div class="mb-10 flex flex-wrap items-center justify-between gap-4 border-y border-op-line py-3"> ${renderComponent($$result2, "ShareButtons", $$ShareButtons, { "url": canonicalUrl, "title": pageData?.title || "Blog post", "text": excerpt, "platforms": ["twitter", "linkedin", "copy", "email"] })} </div> <nav id="post-toc" class="card mb-10 p-5" aria-label="On this page" hidden> <p class="tag-marker mb-3">on this page</p> <ol class="space-y-1.5 text-sm"></ol> </nav> <div class="prose-fusion" style="color:hsl(var(--op-ink));font-size:1.0625rem;line-height:1.85;">${unescapeHTML(body)}</div> </div> </div> ${variants.length ? renderTemplate`<section class="container-fusion" style="padding-top:4rem"> <div class="mx-auto max-w-4xl"> <div class="mb-8 max-w-2xl"> <span class="tag-marker">variants &amp; screenshots</span> <h3 class="mt-3 font-display text-2xl font-bold tracking-tight text-op-ink">See it in each edition</h3> <p class="mt-1 text-sm text-op-muted">A screenshot per variant — open any one to jump straight to the live preview.</p> </div> <div class="grid grid-cols-1 gap-6 md:grid-cols-2"> ${variants.map((v) => renderTemplate`<figure class="card overflow-hidden"> ${v.screenshot_url ? renderTemplate`<img${addAttribute(String(v.screenshot_url), "src")}${addAttribute(String(v.caption || v.name || ""), "alt")} loading="lazy" class="w-full">` : renderTemplate`<div class="post-variant__frame" aria-hidden="true"> <div class="post-variant__chrome"><span></span><span></span><span></span></div> <div class="post-variant__screen"> <span class="post-variant__mark">${String(v.name || "").slice(0, 18)}</span> <span class="post-variant__line"></span> <span class="post-variant__line post-variant__line--short"></span> </div> </div>`} <figcaption class="p-5"> <p class="font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-muted">${String(v.name || "")}</p> ${v.caption && renderTemplate`<p class="mt-1 text-sm text-op-text/70">${String(v.caption)}</p>`} ${v.link_href && renderTemplate`<a${addAttribute(String(v.link_href), "href")} class="mt-3 inline-flex items-center gap-2 font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-link no-underline hover:text-op-link-dark"> ${String(v.link_label || "Open")} ↗
</a>`} </figcaption> </figure>`)} </div> </div> </section>` : null} ${snippets.length ? renderTemplate`<section class="container-fusion" style="padding-top:4rem"> <div class="mx-auto max-w-4xl"> <div class="mb-8 max-w-2xl"> <span class="tag-marker">code sections</span> <h3 class="mt-3 font-display text-2xl font-bold tracking-tight text-op-ink">The code</h3> <p class="mt-1 text-sm text-op-muted">The full code this deep dive walks through — copy the patterns into your own project.</p> </div> <div class="grid grid-cols-1 gap-6 lg:grid-cols-2"> ${snippets.map((snip) => renderTemplate`<figure class="card overflow-hidden"${addAttribute(snip.render_preview && String(snip.language || "").toLowerCase() === "html" ? "true" : void 0, "data-snippet-preview")}> <figcaption class="flex flex-wrap items-center justify-between gap-3 border-b border-op-line bg-op-card px-4 py-2.5"> <span class="font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-ink">${String(snip.title || "")}</span> <div class="flex items-center gap-3"> ${snip.language && renderTemplate`<span class="font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-muted">${String(snip.language)}</span>`} ${snip.render_preview && String(snip.language || "").toLowerCase() === "html" && renderTemplate`<button type="button" class="snippet__preview-toggle btn-secondary !px-3 !py-1.5 !text-[0.65rem]" data-preview-toggle aria-expanded="false">Render preview</button>`} </div> </figcaption> <pre data-preview-code class="overflow-x-auto bg-[#0d0d0d] p-4 font-mono text-[0.78rem] leading-relaxed" style="color:#e6e6e6;"><code>${String(snip.code || "")}</code></pre> ${snip.render_preview && String(snip.language || "").toLowerCase() === "html" && renderTemplate`<div data-preview-pane hidden class="snippet__preview bg-op-paper p-3"> <iframe${addAttribute(`Rendered preview of ${String(snip.title || "HTML sample")}`, "title")} class="snippet__preview-frame" sandbox="" referrerpolicy="no-referrer" loading="lazy"${addAttribute(String(snip.code || ""), "srcdoc")}></iframe> <p class="mt-2 font-mono text-[0.62rem] uppercase tracking-[0.14em] text-op-muted">sandboxed HTML · scripts disabled</p> </div>`} </figure>`)} </div> </div> </section>` : null} <!-- Auth-gated comment section (real API: GET/POST /apis/blog/<slug>/comments/) --> <div class="container-fusion mt-16 pt-12 border-t border-op-line"> <div class="mx-auto max-w-2xl"${addAttribute(slug, "data-slug")} x-data="{
            slug: $root.dataset.slug || '',
            authed: false,
            user: null,
            loading: true,
            comment: '',
            comments: [],
            busy: false,
            async init() {
              try {
                const [statusRes, listRes] = await Promise.all([
                  fetch('/apis/auth/status/', { credentials: 'include', headers: { Accept: 'application/json' } }),
                  fetch(\`/apis/blog/\${this.slug}/comments/\`, { headers: { Accept: 'application/json' } }),
                ]);
                if (statusRes.ok) {
                  const data = await statusRes.json();
                  this.authed = data.authenticated;
                  this.user = data.user;
                }
                if (listRes.ok) {
                  const data = await listRes.json();
                  this.comments = (data.comments || []).map((c) => ({
                    name: c.display || c.author || 'Reader',
                    text: c.body,
                    date: (c.created_at || '').split('T')[0],
                  }));
                }
              } catch (e) { /* offline */ }
              finally { this.loading = false; }
            },
            async submitComment() {
              if (!this.comment.trim()) return;
              this.busy = true;
              try {
                const res = await fetch(\`/apis/blog/\${this.slug}/comments/\`, {
                  method: 'POST',
                  credentials: 'include',
                  headers: {
                    'Content-Type': 'application/json',
                    Accept: 'application/json',
                    'X-CSRFToken': decodeURIComponent(document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] || ''),
                  },
                  body: JSON.stringify({ body: this.comment.trim() }),
                });
                if (res.status === 202) {
                  this.comment = '';
                  window.__showToast?.('Comment submitted for moderation.', 'success');
                } else if (res.ok) {
                  const created = await res.json();
                  this.comments.unshift({
                    name: created.display || created.author || 'Reader',
                    text: created.body,
                    date: (created.created_at || '').split('T')[0],
                  });
                  this.comment = '';
                  window.__showToast?.('Comment added. Thanks for your input!', 'success');
                } else {
                  window.__showToast?.('Comment failed to post — sign in and try again.', 'error');
                }
              } catch (e) {
                window.__showToast?.('Network error — your comment was not posted.', 'error');
              }
              finally { this.busy = false; }
            },
          }"> <h3 class="mb-6 font-display text-xl font-semibold text-op-ink">Comments</h3> <!-- Not logged in --> <template x-if="!loading && !authed"> <div class="card p-6 text-center"> <p class="mb-3 text-sm text-op-muted">Sign in to join the conversation.</p> <button type="button" class="btn-secondary" @click="$dispatch('fusion:open-login')">Sign in</button> </div> </template> <!-- Comment form (logged in) --> <template x-if="!loading && authed"> <div class="mb-8"> <form @submit.prevent="submitComment()" class="space-y-3"> <textarea x-model="comment" rows="3" class="input-field" placeholder="Share your thoughts..." required :disabled="busy"></textarea> <button type="submit" class="btn-primary !px-6 !py-2 text-sm" :disabled="busy"> <span x-show="!busy">Post comment</span> <span x-show="busy" x-cloak>Posting…</span> </button> </form> <p class="mt-2 font-mono text-[0.65rem] text-op-muted">
Commenting as <span class="font-semibold text-op-ink" x-text="user?.display"></span> </p> </div> </template> <!-- Comments list --> <template x-if="comments.length"> <div class="space-y-4"> <template x-for="c in comments" :key="c.date"> <div class="card p-4"> <div class="mb-1 flex items-center gap-2"> <span class="inline-flex h-7 w-7 items-center justify-center rounded-full bg-op-link text-[0.65rem] font-bold text-white" x-text="c.name[0]?.toUpperCase()"></span> <span class="text-sm font-medium text-op-ink" x-text="c.name"></span> <span class="font-mono text-[0.65rem] text-op-muted" x-text="c.date"></span> </div> <p class="text-sm leading-relaxed text-op-ink" x-text="c.text"></p> </div> </template> </div> </template> <!-- Loading --> <template x-if="loading"> <div class="space-y-3 animate-fusion-pulse"> <span class="block h-20 rounded-md bg-op-line/40"></span> <span class="block h-4 w-24 rounded bg-op-line/60"></span> </div> </template> </div> </div> </article>` : renderTemplate`${renderComponent($$result2, "ContentError", $$ContentError, { "label": "Post body unavailable" })}`, relatedPosts.length > 0 && renderTemplate`<section class="container-fusion pb-16"> <div class="mx-auto max-w-4xl"> <div class="mb-8 max-w-2xl"> <span class="tag-marker">keep reading</span> <h2 class="mt-3 font-display text-2xl font-bold tracking-tight text-op-ink">More from the blog</h2> </div> <div class="grid grid-cols-1 gap-6 md:grid-cols-3"> ${relatedPosts.map((post) => renderTemplate`<a${addAttribute(`/blog/${post.slug}/`, "href")} class="card flex flex-col gap-3 p-5 no-underline transition-colors hover:border-op-link/50 hover:text-op-link"> <strong class="font-display text-base font-semibold text-op-ink">${post.title}</strong> <span class="mt-auto font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-link">Read the post →</span> </a>`)} </div> </div> </section>`, renderComponent($$result2, "CTA", $$CTA, { "heading": pageCta?.title || "Most of our builds are open source", "intro": pageCta?.subtitle || "Explore more posts on the AHA stack.", "ctaLabel": pageCta?.primary_cta?.label || "Back to the blog", "ctaHref": pageCta?.primary_cta?.href || "/blog" }), renderComponent($$result2, "Toast", $$Toast, {}), renderComponent($$result2, "HtmxBootstrap", $$HtmxBootstrap, {})) })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/blog/[slug].astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/blog/[slug].astro";
const $$url = "/blog/[slug]";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: $$slug,
  file: $$file,
  getStaticPaths,
  url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
