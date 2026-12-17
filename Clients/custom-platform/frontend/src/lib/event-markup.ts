/**
 * Event card markup — the ONE source of truth for how an event card renders.
 *
 * Imported by both sides of the render contract:
 *   - `EventCard.astro` renders it at build/SSR time, so the static events
 *     index carries real cards (indexable, visible without JavaScript).
 *   - `event-index.ts` re-renders the same markup when the visitor filters,
 *     searches or opens the past archive.
 *
 * Keeping the markup in one pure module means the server-rendered card and
 * the filtered card are identical (no layout jump, no missing icons).
 *
 * Styling lives in `styles/globals.css` (`.op-event-card`, `@layer components`)
 * so both render roads share one document-language: paper sheet, hairline
 * rule, mono metadata, a link-blue CTA.
 */

export interface EventCardInput {
  slug?: string | null;
  title?: string | null;
  description?: string | null;
  short_description?: string | null;
  event_type_label?: string | null;
  location?: string | null;
  start_date?: string | null;
  is_free?: boolean | null;
  price?: string | null;
  currency?: string | null;
  image?: string | null;
}

const ENTITIES: Record<string, string> = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
};

/** HTML-escape a value for safe interpolation into markup. */
export function esc(value: unknown): string {
  return String(value ?? '').replace(/[&<>"']/g, (c) => ENTITIES[c] ?? c);
}

/**
 * The Intl locale to format with.
 *
 * Resolution order: the document's current language (set by `applyLang`, so an
 * Arabic visitor sees Arabic-ordinal dates), then `navigator.language`, then
 * Intl's own default. Guarded for the SSR/build path, where neither `document`
 * nor `navigator` exists — passing nothing lets Intl use the runtime default
 * instead of pinning one locale onto every visitor.
 */
function intlLocale(): string | undefined {
  if (typeof document !== 'undefined' && document.documentElement.lang) {
    return document.documentElement.lang;
  }
  if (typeof navigator !== 'undefined' && navigator.language) {
    return navigator.language;
  }
  return undefined;
}

function formatDate(iso?: string | null): { day: string; month: string; full: string } | null {
  if (!iso) return null;
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return null;
  const locale = intlLocale();
  return {
    day: date.toLocaleString(locale, { day: '2-digit' }),
    month: date.toLocaleString(locale, { month: 'short' }),
    full: date.toLocaleString(locale, {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    }),
  };
}

function formatMoney(price?: string | null, currency?: string | null): string {
  if (price === null || price === undefined || price === '') return '';
  const amount = Number(price);
  if (Number.isNaN(amount)) return String(price);
  try {
    return new Intl.NumberFormat(undefined, {
      style: 'currency',
      currency: (currency || 'EUR').toUpperCase(),
    }).format(amount);
  } catch {
    return `${amount.toFixed(2)} ${currency || 'EUR'}`;
  }
}

const PIN_ICON = `<svg class="op-event-card__meta-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M12 21s-7-4.35-7-11a7 7 0 1114 0c0 6.65-7 11-7 11zM12 12a2.5 2.5 0 100-5 2.5 2.5 0 000 5z" /></svg>`;

const CLOCK_ICON = `<svg class="op-event-card__meta-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>`;

const ARROW_ICON = `<svg class="op-event-card__cta-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5l7 7-7 7" /></svg>`;

/** Options shared by the static card and the filtered re-render. */
export interface EventCardOptions {
  /**
   * `true` (server render) opts into the scroll-reveal animation. The filtered
   * list is injected after Alpine has already walked the DOM, so those cards
   * render pre-revealed instead of staying at opacity 0 forever.
   */
  reveal?: boolean;
}

/**
 * One event card.
 *
 * The register link points at the event's own detail page (where checkout
 * lives); events without a slug fall back to the contact form.
 */
export function eventCardMarkup(
  event: EventCardInput,
  index = 0,
  { reveal = true }: EventCardOptions = {},
): string {
  const date = formatDate(event.start_date);
  const text = String(event.short_description || event.description || '').trim();
  const href = event.slug ? `/events/${encodeURIComponent(String(event.slug))}/` : '/contact/';

  const media = event.image
    ? `<img src="${esc(event.image)}" alt="${esc(event.title)}" loading="lazy" class="op-event-card__img" />`
    : `<div class="op-event-card__placeholder" aria-hidden="true"><span>structa</span><em>events</em></div>`;

  const dateBadge = date
    ? `<div class="op-event-card__date" aria-hidden="true"><span class="op-event-card__day">${esc(date.day)}</span><span class="op-event-card__month">${esc(date.month)}</span></div>`
    : '';

  const type = event.event_type_label
    ? `<span class="op-event-card__type">${esc(event.event_type_label)}</span>`
    : '';

  const price = event.is_free
    ? 'Free'
    : formatMoney(event.price, event.currency);

  const meta: string[] = [];
  if (event.location) meta.push(`<li>${PIN_ICON}${esc(event.location)}</li>`);
  if (date) meta.push(`<li>${CLOCK_ICON}${esc(date.full)}</li>`);
  const metaList = meta.length ? `<ul class="op-event-card__meta">${meta.join('')}</ul>` : '';

  const motion = reveal
    ? `x-data x-intersect="$el.classList.add('reveal-visible')"`
    : '';
  const revealClass = reveal ? '' : ' reveal-visible';
  const priceChip = price
    ? `<span class="op-event-card__price">${esc(price)}</span>`
    : '';

  return `<article class="op-event-card card group${revealClass}" ${motion} style="--reveal-delay: ${index * 70}ms">
  <div class="op-event-card__media">${media}${dateBadge}</div>
  <div class="op-event-card__body">
    <div class="op-event-card__top">${type}${priceChip}</div>
    ${metaList}
    <h3 class="op-event-card__title">${esc(event.title)}</h3>
    ${text ? `<p class="op-event-card__text">${esc(text)}</p>` : ''}
    <a class="op-event-card__cta" href="${esc(href)}">
      <span class="op-event-card__cta-label">Register</span>
      ${ARROW_ICON}
    </a>
  </div>
</article>`;
}

/** Join cards into the grid body (used by SSR and the filtered re-render). */
export function eventCardsMarkup(
  events: EventCardInput[],
  options: EventCardOptions = {},
): string {
  return events.map((event, index) => eventCardMarkup(event, index, options)).join('\n');
}
