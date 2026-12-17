/**
 * Dashboard API client.
 *
 * Every call is same-origin (Vite proxies /api and /apis in development), so
 * the Django session cookie travels with the request. Mutations send the
 * `csrftoken` cookie back as `X-CSRFToken`, which is what the event organizer
 * endpoints require.
 */

export interface SessionUser {
  display?: string;
  email?: string;
  username?: string;
  is_staff?: boolean;
}

export interface Session {
  authenticated: boolean;
  user: SessionUser | null;
  is_staff: boolean;
}

export interface OrganizerEvent {
  slug: string;
  title: string;
  status: string;
  start_date: string | null;
  end_date: string | null;
  location?: string;
  capacity?: number | null;
  seats_left?: number | null;
  registrations?: number;
  revenue?: string | number;
  [key: string]: unknown;
}

export class ApiError extends Error {
  status: number;
  code: string;
  constructor(message: string, status = 0, code = 'error') {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
  }
}

function csrfToken(): string {
  const match = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/);
  return match ? decodeURIComponent(match[1]) : '';
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(path, {
    credentials: 'include',
    ...init,
    headers: {
      Accept: 'application/json',
      ...(init.body ? { 'Content-Type': 'application/json' } : {}),
      ...(init.method && init.method !== 'GET' ? { 'X-CSRFToken': csrfToken() } : {}),
      ...(init.headers ?? {}),
    },
  });

  if (!response.ok) {
    let code = 'error';
    let message = `Request failed (${response.status})`;
    try {
      const payload = (await response.json()) as { code?: string; message?: string; detail?: string };
      code = payload.code ?? code;
      message = payload.message ?? payload.detail ?? message;
    } catch {
      // Non-JSON error body — keep the status message.
    }
    throw new ApiError(message, response.status, code);
  }

  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

/** Current session. Anonymous callers get `{ authenticated: false }`. */
export async function fetchSession(): Promise<Session> {
  try {
    const data = await request<{ authenticated?: boolean; user?: SessionUser }>('/apis/auth/status/');
    return {
      authenticated: Boolean(data.authenticated),
      user: data.user ?? null,
      is_staff: Boolean(data.user?.is_staff),
    };
  } catch {
    return { authenticated: false, user: null, is_staff: false };
  }
}

/** Organizer-scoped events (staff see all, organizers see their own). */
export async function fetchOrganizerEvents(): Promise<OrganizerEvent[]> {
  const data = await request<{ events?: OrganizerEvent[]; data?: OrganizerEvent[] }>(
    '/apis/events/organizer/',
  );
  return data.events ?? data.data ?? [];
}

/** Create a draft event. */
export function createEvent(payload: Record<string, unknown>): Promise<{ event: OrganizerEvent }> {
  return request('/apis/events/organizer/', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

/**
 * Run a lifecycle action on an event (`submit`, `cancel`, `duplicate`,
 * `publish`, `unpublish`, `approve`, `reject`).
 */
export function eventAction(
  slug: string,
  action: string,
  extra: Record<string, unknown> = {},
): Promise<{ event?: OrganizerEvent; status?: string }> {
  return request(`/apis/events/organizer/${encodeURIComponent(slug)}/`, {
    method: 'POST',
    body: JSON.stringify({ action, ...extra }),
  });
}

export interface OrganizerEventDetail extends OrganizerEvent {
  description?: string;
  capacity?: number | null;
  timezone?: string;
  online_join_url?: string;
}

/** One organizer-owned event, including the fields the edit dialog needs. */
export async function fetchOrganizerEvent(slug: string): Promise<OrganizerEventDetail> {
  const data = await request<{ event: OrganizerEventDetail }>(
    `/apis/events/organizer/${encodeURIComponent(slug)}/`,
  );
  return data.event;
}

/** Update a draft or pending-review event (the API rejects other statuses). */
export function updateEvent(
  slug: string,
  payload: Record<string, unknown>,
): Promise<{ event: OrganizerEventDetail; status: string }> {
  return request(`/apis/events/organizer/${encodeURIComponent(slug)}/`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  });
}

/** Delete a draft event. */
export function deleteEvent(slug: string): Promise<{ status: string }> {
  return request(`/apis/events/organizer/${encodeURIComponent(slug)}/`, {
    method: 'DELETE',
  });
}

export interface TicketRow {
  id: number;
  name: string;
  description?: string;
  price: string;
  currency: string;
  capacity: number | null;
  seats_taken: number;
  seats_remaining: number | null;
  sales_start: string | null;
  sales_end: string | null;
  is_active: boolean;
  sort_order: number;
}

export interface TicketCollection {
  tickets: TicketRow[];
  can_edit: boolean;
  event: { slug: string; title: string; status: string };
}

/** Ticket tiers for an organizer-owned event. */
export function fetchTickets(slug: string): Promise<TicketCollection> {
  return request(`/apis/events/organizer/${encodeURIComponent(slug)}/tickets/`);
}

export function createTicket(
  slug: string,
  payload: Record<string, unknown>,
): Promise<{ ticket: TicketRow }> {
  return request(`/apis/events/organizer/${encodeURIComponent(slug)}/tickets/`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function updateTicket(
  slug: string,
  id: number,
  payload: Record<string, unknown>,
): Promise<{ ticket: TicketRow }> {
  return request(
    `/apis/events/organizer/${encodeURIComponent(slug)}/tickets/${id}/`,
    { method: 'PATCH', body: JSON.stringify(payload) },
  );
}

export function deleteTicket(slug: string, id: number): Promise<{ status: string }> {
  return request(
    `/apis/events/organizer/${encodeURIComponent(slug)}/tickets/${id}/`,
    { method: 'DELETE' },
  );
}

export interface RegistrationRow {
  id: number | string;
  user?: { username?: string; email?: string } | string;
  contact_email?: string;
  status?: string;
  quantity?: number;
  total?: string | number;
  currency?: string;
  ticket?: string | null;
  created_at?: string;
  [key: string]: unknown;
}

/** Registrations for one event. */
export async function fetchRegistrations(slug: string): Promise<RegistrationRow[]> {
  const data = await request<{
    registrations?: RegistrationRow[];
    data?: RegistrationRow[];
  }>(`/apis/events/organizer/${encodeURIComponent(slug)}/registrations/`);
  return data.registrations ?? data.data ?? [];
}

/** Check a registration in (or undo the check-in). */
export function checkIn(slug: string, registrationId: number | string): Promise<unknown> {
  return request(
    `/apis/events/organizer/${encodeURIComponent(slug)}/registrations/${registrationId}/check-in/`,
    { method: 'POST', body: JSON.stringify({}) },
  );
}

/**
 * Refund (or, when nothing was collected, cancel) one registration. Staff can
 * act on any event; an organizer only on their own.
 */
export function refundRegistration(
  slug: string,
  registrationId: number | string,
  reason = '',
): Promise<unknown> {
  return request(
    `/apis/events/organizer/${encodeURIComponent(slug)}/registrations/${registrationId}/refund/`,
    { method: 'POST', body: JSON.stringify({ reason }) },
  );
}

/** CSV export URL for an event's attendee sheet. */
export function registrationsExportUrl(slug: string): string {
  return `/apis/events/organizer/${encodeURIComponent(slug)}/registrations/export/`;
}

export interface AnalyticsPayload {
  event: { slug: string; title: string; status: string };
  totals: { views: number; checkout_starts: number; registrations: number; revenue: string | number };
  conversion: { view_to_checkout: number; checkout_to_registration: number };
  by_day: { date: string; views: number; checkout_starts: number; registrations: number; revenue: string | number }[];
}

export function fetchAnalytics(slug: string): Promise<AnalyticsPayload> {
  return request(`/apis/events/organizer/${encodeURIComponent(slug)}/analytics/`);
}

export interface CourseRow {
  id: number;
  title: string;
  slug: string;
  price: number;
  language: string;
  difficulty: string;
  is_featured: boolean;
  rating: number;
  [key: string]: unknown;
}

/** Published course catalog (LMS side of the merged product). */
export async function fetchCourses(): Promise<CourseRow[]> {
  const data = await request<{ data?: CourseRow[] }>('/api/courses/?page=1&per_page=100');
  return data.data ?? [];
}

/** Cloudflare-independent formatting helpers shared by the pages. */
export function formatDate(value: string | null | undefined): string {
  if (!value) return '—';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return String(value);
  return date.toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' });
}

export function formatMoney(value: string | number | null | undefined, currency = 'USD'): string {
  const amount = Number(value ?? 0);
  if (!Number.isFinite(amount)) return String(value ?? '—');
  try {
    return new Intl.NumberFormat(undefined, { style: 'currency', currency }).format(amount);
  } catch {
    return `${amount.toFixed(2)} ${currency}`;
  }
}
