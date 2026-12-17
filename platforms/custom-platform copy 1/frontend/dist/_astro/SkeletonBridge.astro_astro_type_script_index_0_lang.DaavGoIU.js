const e="fusion-skeleton",p={"hero-section":a=>`
    <div class="${e} ${e}--hero-section" aria-hidden="true" data-skeleton>
      <div class="${e}--hero-section__inner">
        <span class="${e}__line--tag" style="width:14rem"></span>
        <span class="${e}__line--hero"></span>
        <span class="${e}__line" style="width:60%"></span>
        <div class="${e}__cta-row">
          <span class="${e}__line--btn" style="width:10rem"></span>
          <span class="${e}__line--btn" style="width:9rem"></span>
        </div>
      </div>
    </div>`,"stats-row":a=>`
    <div class="${e} ${e}--stats py-14" aria-hidden="true" data-skeleton>
      <div class="container-fusion">
        <div class="${e}--card grid-cols-2 md:grid-cols-4">
          ${r(a.count,'<span class="'+e+'__stat"></span>')}
        </div>
      </div>
    </div>`,"features-grid":a=>`
    <div class="${e} ${e}--features py-14" aria-hidden="true" data-skeleton>
      <div class="container-fusion">
        <span class="${e}__line" style="width:30%;margin:0 auto 2rem"></span>
        <div class="${e}--card grid-cols-1 md:grid-cols-3 gap-6">
          ${r(a.count||6,'<div class="'+e+'__feature"><span class="'+e+'__feature-icon"></span><span class="'+e+'__line" style="width:70%"></span><span class="'+e+'__line" style="width:90%"></span></div>')}
        </div>
      </div>
    </div>`,testimonial:()=>`
    <div class="${e} ${e}--testimonial py-10" aria-hidden="true" data-skeleton>
      <span class="${e}__line" style="width:60%;margin:0 auto 1rem;height:1.5rem"></span>
      <span class="${e}__line" style="width:30%;margin:0 auto;height:0.75rem"></span>
    </div>`,"testimonials-carousel":a=>`
    <div class="${e} ${e}--testimonials py-14" aria-hidden="true" data-skeleton>
      <div class="container-fusion">
        <div class="flex gap-6 justify-center">
          ${r(a.count||3,'<div class="'+e+'__testimonial-card"><span class="'+e+'__line" style="width:80%"></span><span class="'+e+'__line" style="width:50%"></span></div>')}
        </div>
      </div>
    </div>`,"pricing-grid":a=>`
    <div class="${e} ${e}--pricing py-14" aria-hidden="true" data-skeleton>
      <div class="container-fusion">
        <span class="${e}__line" style="width:20%;margin:0 auto 2rem"></span>
        <div class="grid-cols-1 md:grid-cols-3 gap-6">
          ${r(a.count||3,'<div class="'+e+'__pricing-card"><span class="'+e+'__line" style="width:50%"></span><span class="'+e+'__line--hero" style="width:60%"></span><span class="'+e+'__line" style="width:100%"></span></div>')}
        </div>
      </div>
    </div>`,"faq-list":a=>`
    <div class="${e} ${e}--faq py-10" aria-hidden="true" data-skeleton>
      ${r(a.count||5,'<div class="'+e+'__faq-row"><span class="'+e+'__line" style="width:80%"></span></div>')}
    </div>`,"cta-banner":()=>`
    <div class="${e} ${e}--cta py-12 text-center" aria-hidden="true" data-skeleton>
      <span class="${e}__line" style="width:40%;margin:0 auto 1rem"></span>
      <span class="${e}__line" style="width:25%;margin:0 auto"></span>
    </div>`,"contact-form":()=>`
    <div class="${e} ${e}--contact py-10" aria-hidden="true" data-skeleton>
      ${r(4,'<span class="'+e+'__line--input"></span>')}
      <span class="' + B + '__line--btn" style="width:8rem"></span>
    </div>`,timeline:a=>`
    <div class="${e} ${e}--timeline py-10" aria-hidden="true" data-skeleton>
      ${r(a.count||4,'<div class="'+e+'__timeline-dot"><span class="'+e+'__line" style="width:70%"></span></div>')}
    </div>`,"team-grid":a=>`
    <div class="${e} ${e}--team py-10" aria-hidden="true" data-skeleton>
      <div class="grid-cols-2 md:grid-cols-4 gap-6">
        ${r(a.count||4,'<div class="text-center"><span class="'+e+'__avatar"></span><span class="'+e+'__line" style="width:50%;margin:0.5rem auto"></span></div>')}
      </div>
    </div>`,"blog-grid":a=>`
    <div class="${e} ${e}--blog py-10" aria-hidden="true" data-skeleton>
      <div class="grid-cols-1 md:grid-cols-3 gap-6">
        ${r(a.count||3,'<div><span class="'+e+'__line" style="height:10rem"></span><span class="'+e+'__line" style="width:70%;margin-top:0.5rem"></span><span class="'+e+'__line" style="width:40%"></span></div>')}
      </div>
    </div>`,card:()=>`
    <div class="${e} ${e}--card" aria-hidden="true" data-skeleton>
      <span class="${e}__line" style="height:8rem"></span>
      <span class="${e}__line" style="width:60%"></span>
      <span class="${e}__line" style="width:90%"></span>
    </div>`,line:()=>`<span class="${e}__line" aria-hidden="true" data-skeleton></span>`};function d(){return`<span class="${e}__line" aria-hidden="true" data-skeleton></span>`}function r(a,s){const n=typeof a=="number"?Math.max(1,Math.round(a)):1;return Array.from({length:n},()=>s).join("")}class l{constructor(s){this.manifest=s,this.entries=s.skeletons??[]}renderAll(){for(const s of this.entries){const n=`[data-fusion-skeleton="${s.component}"]`,t=document.querySelector(n);t&&(t.innerHTML=this.renderSkeleton(s.variant,s.props??{}))}}swap(s,n){const t=document.querySelector(`[data-fusion-skeleton="${s}"]`);t&&(t.outerHTML=n)}getEntries(){return this.entries}renderSkeleton(s,n){const t=p[s]??d;try{return t(n)}catch{return d()}}}if(typeof window<"u"&&window.__FUSION_SKELETON_MANIFEST__){const a=new l(window.__FUSION_SKELETON_MANIFEST__);a.renderAll(),window.__fusionSkeletonBridge=a}class _{constructor(s){this.assetMap=s,this.loaded=new Set,this.observer=null}preloadCritical(s){for(const{component:n}of s){const t=this.assetMap.components[n];t?.preload&&this._preloadEntry(t)}}observeComponents(){if(typeof IntersectionObserver>"u"){for(const s of Object.keys(this.assetMap.components))this.loadComponent(s);return}this.observer=new IntersectionObserver(s=>{for(const n of s)if(n.isIntersecting){const t=n.target.dataset.fusionComponent;t&&(this.loadComponent(t),this.observer.unobserve(n.target))}},{rootMargin:"200px"}),document.querySelectorAll("[data-fusion-component]").forEach(s=>{this.observer.observe(s)})}async loadComponent(s){if(this.loaded.has(s))return;const n=this.assetMap.components[s];if(n){this.loaded.add(s);for(const t of n.css)if(!document.querySelector(`link[href="${t}"]`)){const i=document.createElement("link");i.rel="stylesheet",i.href=t,document.head.appendChild(i)}for(const t of n.js)try{await import(t)}catch{if(!document.querySelector(`script[src="${t}"]`)){const i=document.createElement("script");i.src=t,i.defer=!0,document.body.appendChild(i)}}if(n.vendor){for(const t of n.vendor)if(!document.querySelector(`script[src="${t}"]`)){const i=document.createElement("script");i.src=t,i.defer=!0,document.body.appendChild(i)}}}}isLoaded(s){return this.loaded.has(s)}_preloadEntry(s){for(const n of s.js)if(!document.querySelector(`link[rel="modulepreload"][href="${n}"]`)){const t=document.createElement("link");t.rel="modulepreload",t.href=n,document.head.appendChild(t)}for(const n of s.css)if(!document.querySelector(`link[rel="preload"][href="${n}"]`)){const t=document.createElement("link");t.rel="preload",t.as="style",t.href=n,document.head.appendChild(t)}}}const c=window.__FUSION_SKELETON_MANIFEST__??{skeletons:[]},o=new l(c);c.skeletons.length>0&&(o.renderAll(),window.__fusionSkeletonBridge=o);if(window.__FUSION_COMPONENT_ASSETS__){const a=new _(window.__FUSION_COMPONENT_ASSETS__),n=o.getEntries().filter((t,i)=>i<3);a.preloadCritical(n),a.observeComponents()}document.body.addEventListener("htmx:afterSettle",(a=>{const s=a.detail?.target;if(s){const n=s.dataset.fusionSkeleton;n&&o.swap(n,s.innerHTML)}}));
