/**
 * Events islands — the calendar filter and the registration checkout.
 *
 * Both are plain Alpine factories from src/lib (the same module the Astro
 * pages import at build time, so SSR markup and client re-renders cannot
 * drift). Registering them through the island registry keeps them documented,
 * observable (`data-island-ready`) and re-scanned after HTMX swaps.
 */
import { eventCheckout } from '@/lib/event-checkout';
import { eventIndex } from '@/lib/event-index';

/** @type {import('./registry.ts').IslandDefinition} */
export const eventIndexIsland = {
  name: 'event-index',
  data: 'eventIndex',
  description: 'Calendar search, type/mode filters and the past archive.',
  emits: [],
  listens: [],
  register(alpine) {
    alpine.data('eventIndex', (...args) => eventIndex(...args));
  },
};

/** @type {import('./registry.ts').IslandDefinition} */
export const eventCheckoutIsland = {
  name: 'event-checkout',
  data: 'eventCheckout',
  description: 'Live seat availability, ticket choice and payment for one event.',
  emits: [],
  listens: ['fusion:open-login'],
  register(alpine) {
    alpine.data('eventCheckout', (...args) => eventCheckout(...args));
  },
};
