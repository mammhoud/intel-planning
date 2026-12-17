/**
 * Event card markup — the ONE source of truth for how an event card renders.
 *
 * Imported by both sides of the render contract:
 *   - `EventCard.astro` renders it at build/SSR time, so the static events
 *     index carries real cards.
 *   - `event-index.ts` re-renders the same markup when the visitor filters,
 *     searches or opens the past archive.
 *
 * Keeping the markup in one pure module means the server-rendered card and
 * the filtered card are identical (no layout jump, no missing icons).
 */

export interface EventCardInput {
  slug?: string | null;
  title?: string | null;
  description?: string | null;
  short_description?: string | null;
  event_type_label?: string | null;
  location?: string | null;
  start_date?: string | null;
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

function formatDate(iso?: string | null): { day: string; month: string; full: string } | null {
  if (!iso) return null;
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return null;
  return {
    day: date.toLocaleDateString('en-US', { day: '2-digit' }),
    month: date.toLocaleDateString('en-US', { month: 'short' }),
    full: date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    }),
  };
}

const PIN_ICON = `<svg class="fu-event-card__meta-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M12 21s-7-4.35-7-11a7 7 0 1114 0c0 6.65-7 11-7 11zM12 12a2.5 2.5 0 100-5 2.5 2.5 0 000 5z" /></svg>`;

const CLOCK_ICON = `<svg class="fu-event-card__meta-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>`;

const ARROW_ICON = `<svg class="fu-event-card__cta-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5l7 7-7 7" /></svg>`;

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
    ? `<img src="${esc(event.image)}" alt="${esc(event.title)}" loading="lazy" class="fu-event-card__img" />`
    : `<div class="fu-event-card__placeholder" aria-hidden="true">Evidara</div>`;

  const dateBadge = date
    ? `<div class="fu-event-card__date" aria-hidden="true"><span class="fu-event-card__day">${esc(date.day)}</span><span class="fu-event-card__month">${esc(date.month)}</span></div>`
    : '';

  const type = event.event_type_label
    ? `<span class="fu-event-card__type">${esc(event.event_type_label)}</span>`
    : '';

  const meta: string[] = [];
  if (event.location) meta.push(`<li>${PIN_ICON}${esc(event.location)}</li>`);
  if (date) meta.push(`<li>${CLOCK_ICON}${esc(date.full)}</li>`);
  const metaList = meta.length ? `<ul class="fu-event-card__meta">${meta.join('')}</ul>` : '';

  const motion = reveal
    ? `x-data x-intersect="$el.classList.add('reveal-visible')"`
    : '';
  const revealClass = reveal ? '' : ' reveal-visible';

  return `<article class="fu-event-card group${revealClass}" ${motion} style="--reveal-delay: ${index * 70}ms">
  <div class="fu-event-card__media">${media}${dateBadge}</div>
  <div class="fu-event-card__body">
    ${type}
    ${metaList}
    <h3 class="fu-event-card__title">${esc(event.title)}</h3>
    ${text ? `<p class="fu-event-card__text">${esc(text)}</p>` : ''}
    <a class="fu-event-card__cta" href="${esc(href)}">
      <span class="fu-event-card__cta-label">Register</span>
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
