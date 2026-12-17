/**
 * event-index — the events page filters, search and past archive.
 *
 * The page ships every upcoming event server-rendered, so it reads correctly
 * without JavaScript. This component only takes over once the visitor
 * searches, filters or opens the archive: it asks `/apis/events/` for the
 * matching rows and re-renders them with the same markup module the server
 * used (`lib/event-markup.ts`).
 */

import { fetchEventList, EventsApiFailure, type EventFacet, type EventSummary } from './api';
import { eventCardsMarkup } from './event-markup';

/**
 * Filter options. These mirror ``Event.EventType`` / ``Event.LocationMode`` on
 * the backend; the first successful request replaces them with the server's own
 * facet labels, so a taxonomy change flows through without a rebuild.
 */
export const EVENT_TYPE_OPTIONS: EventFacet[] = [
  { value: 'workshop', label: 'Workshop' },
  { value: 'seminar', label: 'Seminar' },
  { value: 'conference', label: 'Conference' },
  { value: 'webinar', label: 'Webinar' },
  { value: 'meetup', label: 'Meetup' },
  { value: 'in_person', label: 'In person' },
  { value: 'hybrid', label: 'Hybrid' },
  { value: 'other', label: 'Other' },
];

export const EVENT_MODE_OPTIONS: EventFacet[] = [
  { value: 'online', label: 'Online' },
  { value: 'in_person', label: 'In person' },
  { value: 'hybrid', label: 'Hybrid' },
];

export interface EventIndexConfig {
  /** Facets baked at build time so the selects work before any request. */
  facets?: { types: EventFacet[]; modes: EventFacet[] };
  perPage?: number;
  gridId?: string;
}

export interface EventIndexState {
  q: string;
  type: string;
  mode: string;
  when: 'upcoming' | 'past' | 'all';
  page: number;
  pages: number;
  count: number;
  perPage: number;
  results: EventSummary[];
  facets: { types: EventFacet[]; modes: EventFacet[] };
  loading: boolean;
  loaded: boolean;
  error: string;
}

export function eventIndex(config: EventIndexConfig = {}) {
  const gridId = config.gridId ?? 'event-grid-live';

  return {
    q: '',
    type: '',
    mode: '',
    when: 'upcoming' as EventIndexState['when'],
    page: 1,
    pages: 1,
    count: 0,
    perPage: config.perPage ?? 12,
    results: [] as EventSummary[],
    facets: config.facets ?? { types: EVENT_TYPE_OPTIONS, modes: EVENT_MODE_OPTIONS },
    loading: false,
    loaded: false,
    error: '',

    /** True once any filter differs from the server-rendered default view. */
    get isFiltered(): boolean {
      return Boolean(this.q || this.type || this.mode || this.when !== 'upcoming');
    },

    /** "12 events · 1–12 of 12" — screen-reader friendly status line. */
    get summary(): string {
      if (!this.loaded) return '';
      if (!this.count) return 'No events match these filters';
      const first = (this.page - 1) * this.perPage + 1;
      const last = Math.min(this.page * this.perPage, this.count);
      const range = this.count > this.perPage ? ` · ${first}–${last} of ${this.count}` : '';
      return `${this.count} ${this.count === 1 ? 'event' : 'events'}${range}`;
    },

    render(): void {
      const grid = document.getElementById(gridId);
      if (!grid) return;
      grid.innerHTML = eventCardsMarkup(this.results, { reveal: false });
    },

    syncUrl(): void {
      if (typeof window === 'undefined') return;
      const url = new URL(window.location.href);
      const pairs: Array<[string, string]> = [
        ['event_q', this.q],
        ['event_type', this.type],
        ['event_mode', this.mode],
        ['event_when', this.when === 'upcoming' ? '' : this.when],
      ];
      for (const [key, value] of pairs) {
        if (value) url.searchParams.set(key, value);
        else url.searchParams.delete(key);
      }
      window.history.replaceState({}, '', url);
    },

    async request(page = 1, append = false): Promise<void> {
      this.loading = true;
      this.error = '';
      try {
        const payload = await fetchEventList(
          {
            q: this.q.trim(),
            type: this.type,
            mode: this.mode,
            when: this.when,
            page,
            per_page: this.perPage,
          },
          true,
        );
        this.page = payload.page;
        this.pages = payload.pages;
        this.count = payload.count;
        this.facets = payload.facets ?? this.facets;
        this.results = append ? [...this.results, ...payload.results] : payload.results;
        this.loaded = true;
        this.render();
        this.syncUrl();
      } catch (error) {
        this.error =
          error instanceof EventsApiFailure
            ? error.message
            : 'The event list could not be loaded. Please try again.';
      } finally {
        this.loading = false;
      }
    },

    async applyFilters(): Promise<void> {
      await this.request(1);
    },

    async setWhen(when: EventIndexState['when']): Promise<void> {
      this.when = when;
      await this.request(1);
    },

    async loadMore(): Promise<void> {
      if (this.page >= this.pages || this.loading) return;
      await this.request(this.page + 1, true);
    },

    async reset(): Promise<void> {
      this.q = '';
      this.type = '';
      this.mode = '';
      this.when = 'upcoming';
      this.page = 1;
      this.pages = 1;
      this.count = 0;
      this.results = [];
      this.loaded = false;
      this.error = '';
      const grid = document.getElementById(gridId);
      if (grid) grid.innerHTML = '';
      this.syncUrl();
    },

    /** Restore a shareable filtered view from the URL on first paint. */
    init(): void {
      if (typeof window === 'undefined') return;
      const params = new URLSearchParams(window.location.search);
      const q = params.get('event_q') ?? '';
      const type = params.get('event_type') ?? '';
      const mode = params.get('event_mode') ?? '';
      const when = (params.get('event_when') ?? '') as EventIndexState['when'];
      if (!q && !type && !mode && !when) return;
      this.q = q;
      this.type = type;
      this.mode = mode;
      if (when === 'past' || when === 'all') this.when = when;
      void this.request(1);
    },
  };
}
