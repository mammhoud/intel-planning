/**
 * profile-events — the event half of the profile page.
 *
 * Two panels share one sign-in:
 *
 *   - **My registrations** reads `/apis/events/registrations/` and cancels (or
 *     refunds) a seat through `/apis/events/registrations/<id>/cancel/`.
 *   - **Publish an event** reads `/apis/events/organizer/`. The backend decides
 *     who may publish (`ADM`/`EMP` profile types plus staff); the panel only
 *     renders the form when the API says the account is allowed.
 *
 * Kept out of the page's inline Alpine object so the learning dashboard and
 * this surface can fail independently.
 */

import {
  cancelRegistration,
  createOrganizerEvent,
  EventsApiFailure,
  fetchMyRegistrations,
  fetchOrganizerEvents,
  type EventSummary,
  type ProfileRegistration,
} from './api';

export interface ProfileEventForm {
  title: string;
  description: string;
  event_type: string;
  start_date: string;
  location: string;
  capacity: string;
  is_free: boolean;
}

export function profileEvents() {
  return {
    loading: true,
    error: '',
    notice: '',
    upcoming: [] as ProfileRegistration[],
    past: [] as ProfileRegistration[],
    busyId: null as number | null,

    canOrganize: false,
    organized: [] as EventSummary[],
    saving: false,
    formError: '',
    form: {
      title: '',
      description: '',
      event_type: 'workshop',
      start_date: '',
      location: '',
      capacity: '',
      is_free: false,
    } as ProfileEventForm,

    async init(): Promise<void> {
      // Signed-out visitors never render this block; a 401 here just hides it.
      await Promise.all([this.loadRegistrations(), this.loadOrganizer()]);
      this.loading = false;
    },

    async loadRegistrations(): Promise<void> {
      try {
        const payload = await fetchMyRegistrations();
        this.upcoming = payload.upcoming || [];
        this.past = payload.past || [];
      } catch (error) {
        if (error instanceof EventsApiFailure && error.status === 401) return;
        this.error = this.messageFor(error);
      }
    },

    async loadOrganizer(): Promise<void> {
      try {
        const payload = await fetchOrganizerEvents();
        this.canOrganize = Boolean(payload.can_organize);
        this.organized = payload.events || [];
      } catch (error) {
        // Organizer data is optional; never block the registrations panel.
        if (error instanceof EventsApiFailure && error.status === 401) return;
      }
    },

    messageFor(error: unknown): string {
      if (error instanceof EventsApiFailure) {
        return error.message || 'Something went wrong. Please try again.';
      }
      return 'We could not reach the event service. Please try again.';
    },

    formatDate(iso: string | null): string {
      if (!iso) return 'Date to be confirmed';
      const date = new Date(iso);
      if (Number.isNaN(date.getTime())) return 'Date to be confirmed';
      return date.toLocaleDateString(undefined, {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    },

    async cancel(registration: ProfileRegistration): Promise<void> {
      const paid = Number(registration.total) > 0;
      const prompt = paid
        ? 'Cancel this registration? Any payment is refunded through the original provider.'
        : 'Cancel this registration?';
      if (typeof window !== 'undefined' && !window.confirm(prompt)) return;

      this.busyId = registration.id;
      this.error = '';
      this.notice = '';
      try {
        await cancelRegistration(registration.id);
        this.notice = paid ? 'Registration cancelled and refunded.' : 'Registration cancelled.';
        await this.loadRegistrations();
      } catch (error) {
        this.error = this.messageFor(error);
      } finally {
        this.busyId = null;
      }
    },

    async createEvent(): Promise<void> {
      this.saving = true;
      this.formError = '';
      this.notice = '';
      try {
        const payload = await createOrganizerEvent({
          title: this.form.title.trim(),
          description: this.form.description.trim(),
          event_type: this.form.event_type,
          start_date: this.form.start_date ? new Date(this.form.start_date).toISOString() : '',
          location: this.form.location.trim(),
          capacity: this.form.capacity ? Number(this.form.capacity) : null,
          is_free: this.form.is_free,
          // Drafts stay off the public site until an organizer publishes them.
          is_visible: false,
        });
        this.organized = [payload.event, ...this.organized];
        this.form = {
          title: '',
          description: '',
          event_type: 'workshop',
          start_date: '',
          location: '',
          capacity: '',
          is_free: false,
        };
        this.notice = 'Event saved as a draft. Staff can publish it from the Wagtail admin.';
      } catch (error) {
        this.formError = this.messageFor(error);
      } finally {
        this.saving = false;
      }
    },
  };
}
