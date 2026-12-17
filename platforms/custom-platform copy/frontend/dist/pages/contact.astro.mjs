import { c as createAstro, a as createComponent, m as maybeRenderHead, d as addAttribute, b as renderTemplate, r as renderComponent } from '../chunks/astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import { e as browserEndpoint, c as cachedSiteSettings, a as cachedNavigation, g as cachedContact, $ as $$Layout } from '../chunks/Layout_D8SAhnx1.mjs';
import 'clsx';
import { $ as $$HtmxBootstrap } from '../chunks/HtmxBootstrap_DjKEgiYu.mjs';
import { $ as $$Toast } from '../chunks/Toast_Bt0iIehT.mjs';
export { renderers } from '../renderers.mjs';

const $$Astro$2 = createAstro("https://landing.custom-platform");
const $$ContactForm = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$2, $$props, $$slots);
  Astro2.self = $$ContactForm;
  const {
    methods: propMethods,
    topics = [],
    formTitle = "Send us a message",
    formDescription = "Fill out the form and our team will get back to you.",
    sectionTitle = "Get in touch",
    sectionDescription = "Have a question or want to work with us? Send a message and we'll reply within one business day."
  } = Astro2.props;
  const methods = propMethods && propMethods.length > 0 ? propMethods : [
    { type: "email", label: "Email", value: "operit.softwares@gmail.com", href: "mailto:operit.softwares@gmail.com" },
    { type: "address", label: "GitHub", value: "github.com/mammhoud", href: "https://github.com/mammhoud" },
    { type: "hours", label: "Portfolio", value: "mammhoud.github.io", href: "https://mammhoud.github.io" },
    { type: "address", label: "LinkedIn", value: "linkedin.com/in/mammhoud", href: "https://linkedin.com/in/mammhoud" }
  ];
  const contactEndpoint = browserEndpoint("/fragment/contact/");
  const assessmentTopic = "infrastructure-and-ai-assessment";
  const topicOptions = Array.from(/* @__PURE__ */ new Set([assessmentTopic, ...topics]));
  const topicOptionsJson = JSON.stringify(topicOptions);
  const methodIcons = {
    email: "M3 8l7.5 5L18 8M4 19h16a1 1 0 001-1V6a1 1 0 00-1-1H4a1 1 0 00-1 1v12a1 1 0 001 1z",
    phone: "M22 16.9v3a2 2 0 01-2.2 2 19.8 19.8 0 01-8.6-3.1 19.5 19.5 0 01-6-6A19.8 19.8 0 012 4.2 2 2 0 014 2h3a2 2 0 012 1.7c.1 1 .4 2 .7 2.9a2 2 0 01-.5 2.1L8 10a16 16 0 006 6l1.3-1.2a2 2 0 012.1-.5c.9.3 1.9.6 2.9.7a2 2 0 011.7 2z",
    address: "M17.7 2.9A8 8 0 0010 21a8 8 0 007.7-18.1zM10 11a2 2 0 100-4 2 2 0 000 4z",
    hours: "M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"
  };
  return renderTemplate`${maybeRenderHead()}<section id="contact" class="contact-form"> <div class="container-fusion"> <div class="contact-form__grid"> <div class="contact-form__info"> <div> <h2 class="mb-2 font-display text-3xl font-bold tracking-tight text-op-ink">${sectionTitle}</h2> <p class="text-op-muted">${sectionDescription}</p> </div> ${methods.map((method) => renderTemplate`<div class="card flex items-start gap-4 p-5"> <div class="flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-md border border-op-line bg-op-card text-op-link"> <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round"${addAttribute(methodIcons[method.type] || methodIcons.email, "d")}></path> </svg> </div> <div> <h3 class="text-sm font-semibold text-op-ink">${method.label}</h3> ${method.href ? renderTemplate`<a${addAttribute(method.href, "href")} class="text-sm text-op-muted transition-colors hover:text-op-link"> ${method.value} </a>` : renderTemplate`<p class="text-sm text-op-muted">${method.value}</p>`} </div> </div>`)} </div> <div class="contact-form__form"> <form class="card p-8"${addAttribute(topicOptionsJson, "data-topic-options")}${addAttribute(contactEndpoint, "data-contact-endpoint")} x-data="{
            form: {
              name: '',
              email: '',
              subject: '',
              topic: '',
              message: '',
              website: '',
            },
            errors: {},
            submitting: false,
            init() {
              try {
                const allowed = JSON.parse($el.dataset.topicOptions || '[]');
                const requested = new URLSearchParams(window.location.search).get('topic') || '';
                if (allowed.includes(requested)) this.form.topic = requested;
              } catch {
                this.form.topic = '';
              }
              if (this.form.topic === 'infrastructure-and-ai-assessment') {
                this.form.subject = 'Free infrastructure, AI, and automation assessment';
              }
            },
            validate() {
              this.errors = {};
              if (!this.form.name.trim()) this.errors.name = 'Please enter your name.';
              if (!this.form.email.includes('@') || !this.form.email.includes('.')) this.errors.email = 'Please enter a valid email.';
              if (!this.form.subject.trim()) this.errors.subject = 'Please add a subject.';
              if (!this.form.topic.trim()) this.errors.topic = 'Please choose a topic.';
              if (this.form.message.trim().length < 10) this.errors.message = 'Message must be at least 10 characters.';
              return Object.keys(this.errors).length === 0;
            },
            submit() {
              if (!this.validate()) return;
              this.submitting = true;
              fetch($el.dataset.contactEndpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'HX-Request': 'true' },
                body: JSON.stringify(this.form),
              }).then((res) => {
                this.submitting = false;
                if (res.ok) {
                  this.form = { name: '', email: '', subject: '', topic: '', message: '', website: '' };
                  $store.toast.show('Message sent successfully! We\u2019ll get back to you soon.');
                } else {
                  $store.toast.show('Failed to send message. Please try again.', 'error');
                }
              }).catch(() => {
                this.submitting = false;
                $store.toast.show('Network error. Please try again in a moment.', 'error');
              });
            },
          }" @submit.prevent="submit()" novalidate> <!-- Honeypot: invisible to visitors, filled by bots. The server
               answers as if sent but stores and notifies nothing. --> <div aria-hidden="true" style="position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;"> <label for="cf-website">Leave this field empty</label> <input id="cf-website" type="text" x-model="form.website" tabindex="-1" autocomplete="off"> </div> <div class="mb-7 border-b border-op-line pb-5"> <h3 class="font-display text-2xl font-semibold tracking-tight text-op-ink">${formTitle}</h3> <p class="mt-2 text-sm leading-relaxed text-op-muted">${formDescription}</p> </div> <div class="contact-form__fields"> <div> <label for="cf-name" class="form-label">Name</label> <input id="cf-name" type="text" class="input-field" placeholder="Your name" x-model="form.name" :class="errors.name && 'border-red-400 focus:border-red-400 focus:ring-red-400/20'"> <p class="mt-1 text-xs text-red-500" x-show="errors.name" x-text="errors.name"></p> </div> <div> <label for="cf-email" class="form-label">Email</label> <input id="cf-email" type="email" class="input-field" placeholder="your@email.com" x-model="form.email" :class="errors.email && 'border-red-400 focus:border-red-400 focus:ring-red-400/20'"> <p class="mt-1 text-xs text-red-500" x-show="errors.email" x-text="errors.email"></p> </div> </div> <div class="mb-4"> <label for="cf-topic" class="form-label">What can we help with?</label> <select id="cf-topic" class="input-field" x-model="form.topic" :class="errors.topic && 'border-red-400 focus:border-red-400 focus:ring-red-400/20'"> <option value="">Choose a topic…</option> ${topicOptions.map((topic) => renderTemplate`<option${addAttribute(topic, "value")}>${topic === assessmentTopic ? "Free infrastructure, AI, and automation assessment" : topic}</option>`)} </select> <p class="mt-1 text-xs text-red-500" x-show="errors.topic" x-text="errors.topic"></p> </div> <div class="mb-4"> <label for="cf-subject" class="form-label">Subject</label> <input id="cf-subject" type="text" class="input-field" placeholder="How can we help?" x-model="form.subject" :class="errors.subject && 'border-red-400 focus:border-red-400 focus:ring-red-400/20'"> <p class="mt-1 text-xs text-red-500" x-show="errors.subject" x-text="errors.subject"></p> </div> <div class="mb-6"> <label for="cf-message" class="form-label">Message</label> <textarea id="cf-message" rows="5" class="input-field resize-none" placeholder="Tell us more about your inquiry…" x-model="form.message" :class="errors.message && 'border-red-400 focus:border-red-400 focus:ring-red-400/20'"></textarea> <p class="mt-1 text-xs text-red-500" x-show="errors.message" x-text="errors.message"></p> </div> <button type="submit" class="btn-primary w-full" :disabled="submitting"> <svg x-show="submitting" x-cloak class="h-5 w-5 animate-spin" fill="none" viewBox="0 0 24 24" aria-hidden="true"> <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle> <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.4 0 0 5.4 0 12h4z"></path> </svg> <span x-show="!submitting">Send Message</span> <span x-show="submitting" x-cloak>Sending…</span> </button> </form> </div> </div> </div> </section>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/blocks/ContactForm.astro", void 0);

const $$Astro$1 = createAstro("https://landing.custom-platform");
const $$NewsletterSubscribe = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$1, $$props, $$slots);
  Astro2.self = $$NewsletterSubscribe;
  const {
    title = "Stay in the loop",
    description = "Get product updates, new releases, and technical posts \u2014 one email a month, no spam.",
    placeholder = "you@example.com",
    buttonLabel = "Subscribe",
    privacyNote = "No spam. Unsubscribe anytime."
  } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<section class="newsletter"> <div class="newsletter__inner"> <div class="newsletter__content"> <h2 class="newsletter__heading">${title}</h2> ${description && renderTemplate`<p class="newsletter__text">${description}</p>`} <form hx-post="/api/newsletter/subscribe/" hx-target="#newsletter-feedback" hx-swap="innerHTML" hx-indicator="#newsletter-spinner" class="newsletter__form"> <!-- Honeypot: invisible to visitors, filled by bots. The server accepts
             the post but stores and sends nothing when it is not empty. --> <div aria-hidden="true" style="position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;"> <label for="newsletter-website">Leave this field empty</label> <input id="newsletter-website" type="text" name="website" tabindex="-1" autocomplete="off"> </div> <label for="newsletter-email" class="sr-only">Email address</label> <input id="newsletter-email" type="email" name="email" required${addAttribute(placeholder, "placeholder")} class="newsletter__input"> <button type="submit" class="btn-primary shrink-0"> <span id="newsletter-spinner" class="htmx-indicator mr-1 inline-block h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent" aria-hidden="true"></span> ${buttonLabel} </button> </form> <div id="newsletter-feedback" class="newsletter__feedback"></div> ${privacyNote && renderTemplate`<p class="newsletter__privacy">${privacyNote}</p>`} </div> </div> </section>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/blocks/NewsletterSubscribe.astro", void 0);

const $$Astro = createAstro("https://landing.custom-platform");
const $$Contact = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$Contact;
  let siteSettings;
  let navData;
  let contactData;
  try {
    [siteSettings, navData, contactData] = await Promise.all([
      cachedSiteSettings(),
      cachedNavigation(Astro2.url.pathname),
      cachedContact()
    ]);
  } catch {
  }
  const methods = contactData?.methods;
  return renderTemplate`${renderComponent($$result, "Layout", $$Layout, { "title": contactData?.title, "description": contactData?.description, "navItems": navData?.nav_items, "siteSettings": siteSettings, "pageSlug": "contact" }, { "default": async ($$result2) => renderTemplate` ${maybeRenderHead()}<section class="section-hero reg-marks overflow-hidden py-16"> <div class="container-fusion"> <div class="mx-auto max-w-2xl text-center"> <p class="tag-marker mb-5">contact</p> <h1 class="mb-4 font-display text-4xl font-bold tracking-tight md:text-5xl">${contactData?.title || "Contact Us"}</h1> <p class="text-lg text-op-muted">${contactData?.description || "We'd love to hear from you. Send a message and we'll get back to you soon."}</p> </div> </div> </section> <div class="py-14"> ${renderComponent($$result2, "ContactForm", $$ContactForm, { "methods": methods, "topics": contactData?.topics, "formTitle": contactData?.form_title, "formDescription": contactData?.form_description })} </div> ${renderComponent($$result2, "NewsletterSubscribe", $$NewsletterSubscribe, {})} ${renderComponent($$result2, "Toast", $$Toast, {})} ${renderComponent($$result2, "HtmxBootstrap", $$HtmxBootstrap, {})} ` })}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/contact.astro", void 0);

const $$file = "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/pages/contact.astro";
const $$url = "/contact";

const _page = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: $$Contact,
  file: $$file,
  url: $$url
}, Symbol.toStringTag, { value: 'Module' }));

const page = () => _page;

export { page };
