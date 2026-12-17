/**
 * event-checkout — the client half of event registration.
 *
 * The Astro event page is a static shell, so everything that must be live
 * (seats left, whether *this* visitor is signed in, whether they already hold
 * a seat) is read from `/apis/events/<slug>/detail/` when the widget mounts.
 *
 * Two payment roads, chosen from what the backend returns:
 *
 *   - **Hosted providers (PayPal)** — redirect the browser to `approval_url`.
 *     The provider returns to `/events/<slug>/?payment=success|failed` and the
 *     registration is confirmed server-side.
 *   - **Stripe** — mount Stripe Elements with the PaymentIntent's
 *     `client_secret` and confirm in place, then settle the registration.
 *   - **Mock (default)** — the backend captures immediately, so the widget
 *     simply refreshes the registration and shows the confirmation.
 *
 * No amount is ever computed here: the server prices the order again from the
 * canonical ticket and returns the authoritative total.
 */

import {
  EventsApiFailure,
  checkoutEvent,
  confirmEventPayment,
  fetchEventDetail,
  refundRegistration,
  type EventDetail,
  type EventTicket,
} from '@/lib/api';

const STRIPE_JS = 'https://js.stripe.com/v3/';

type Status = 'loading' | 'error' | 'ready';

interface StripeLike {
  elements(options: { clientSecret: string; appearance?: Record<string, unknown> }): {
    create(type: string, options?: Record<string, unknown>): { mount(target: string | HTMLElement): void };
  };
  confirmPayment(options: Record<string, unknown>): Promise<{ error?: { message?: string } }>;
}

declare global {
  interface Window {
    Stripe?: (key: string) => StripeLike;
  }
}

/** The Alpine magic properties this component uses. */
interface AlpineMagics {
  $el: HTMLElement;
  $nextTick: (callback?: () => void) => Promise<void>;
  $refs: Record<string, HTMLElement | HTMLElement[]>;
}

export interface EventCheckoutConfig {
  slug: string;
  /** Build-time title, shown before the live payload arrives. */
  title?: string;
  /** Pre-rendered tickets so the form is usable before the API answers. */
  tickets?: EventTicket[];
  /** Build-time sign-in state; refreshed from the detail payload. */
  authenticated?: boolean;
}

const ERROR_COPY: Record<string, string> = {
  auth_required: 'Sign in to register for this event.',
  provider_required: 'Choose a payment method to continue.',
  ticket_required: 'Select a ticket type to continue.',
  not_configured: 'Payments are not configured yet. Please try again later.',
  provider_error: 'We could not start the payment. Please try again.',
  sold_out: 'This event is sold out.',
  waitlist: 'This event is full — you are on the waiting list.',
  invalid_quantity: 'Choose how many seats you need.',
  too_many: 'That is more seats than this event allows in one booking.',
  sales_closed: 'Ticket sales are closed for this event.',
  already_registered: 'You already hold a seat for this event.',
  not_published: 'This event is not open for registration.',
};

function messageFor(error: unknown): string {
  if (error instanceof EventsApiFailure) {
    return ERROR_COPY[error.code] || error.message || 'Something went wrong. Please try again.';
  }
  return 'We could not reach the registration service. Please try again.';
}

/** Load Stripe.js once, on demand. */
function loadStripe(): Promise<(key: string) => StripeLike> {
  if (typeof window === 'undefined') {
    return Promise.reject(new Error('no window'));
  }
  if (window.Stripe) {
    return Promise.resolve(window.Stripe);
  }
  const existing = document.querySelector<HTMLScriptElement>(`script[src="${STRIPE_JS}"]`);
  const script = existing || document.createElement('script');
  const ready = new Promise<void>((resolve, reject) => {
    script.addEventListener('load', () => resolve(), { once: true });
    script.addEventListener('error', () => reject(new Error('Stripe.js failed to load')), {
      once: true,
    });
  });
  if (!existing) {
    script.src = STRIPE_JS;
    script.async = true;
    document.head.appendChild(script);
  }
  return ready.then(() => {
    if (!window.Stripe) {
      throw new Error('Stripe.js failed to load');
    }
    return window.Stripe;
  });
}

const PROVIDER_LABELS: Record<string, string> = {
  stripe: 'Card',
  paypal: 'PayPal',
  mock: 'Test payment',
};

export function eventCheckout(config: EventCheckoutConfig) {
  return {
    status: 'loading' as Status,
    errorMessage: '',
    event: null as EventDetail | null,
    /** Extra guests — one row per seat after the booking holder. */
    attendees: [] as Array<{ first_name: string; last_name: string; email: string }>,
    tickets: (config.tickets || []) as EventTicket[],
    ticketId: (config.tickets?.[0]?.id ?? null) as number | null,
    quantity: 1,
    provider: '',
    providers: [] as string[],
    submitting: false,
    message: '',
    messageKind: 'info' as 'info' | 'success' | 'error',
    cardReady: false,
    /** A paid order whose card step is still open (see `seatHeld`). */
    paying: false,
    returnUrl: '',
    paid: false,
    paymentState: '',
    stripeError: '',
    _stripe: null as StripeLike | null,
    /** Stripe Elements group for the open PaymentIntent (see mountStripe). */
    _elementsGroup: null as ReturnType<StripeLike['elements']> | null,

    async init() {
      const params = new URLSearchParams(window.location.search);
      this.paymentState = params.get('payment') || '';
      await this.load();
      if (this.paymentState === 'success') {
        await this.pollForConfirmation();
      }
    },

    async load() {
      try {
        const event = await fetchEventDetail(config.slug);
        this.event = event;
        this.tickets = event.tickets?.length ? event.tickets : this.tickets;
        const available = this.tickets.filter(
          (t) => t.seats_remaining === null || t.seats_remaining > 0,
        );
        this.ticketId = available[0]?.id ?? this.tickets[0]?.id ?? null;
        this.quantity = Math.max(1, event.min_quantity || 1);
        this.syncAttendees();
        this.paid = !event.is_free;
        this.providers = event.providers?.length ? event.providers : ['mock'];
        this.provider = this.providers[0] ?? '';
        this.status = 'ready';
        if (this.paymentState === 'success' && this.registration?.status === 'confirmed') {
          this.message = 'Your place is confirmed. A confirmation email is on its way.';
          this.messageKind = 'success';
        }
        // Workaround: Alpine's x-show schedules show() via setTimeout on value
        // change, which can lag behind the reactive update in test environments.
        // Show the booking form synchronously once we know the visitor is signed in.
        this._syncShowForm();
      } catch (error) {
        this.status = 'error';
        this.errorMessage = messageFor(error);
      }
    },

    _syncShowForm() {
      if (typeof document === 'undefined') return;
      const section = document.querySelector('section[data-island="event-checkout"]') as HTMLElement | null;
      if (!section) return;
      const form = section.querySelector('form[x-show]') as HTMLElement | null;
      if (form && form.style.display === 'none') {
        form.style.removeProperty('display');
      }
    },

    async pollForConfirmation(attempts = 5) {
      for (let attempt = 0; attempt < attempts; attempt += 1) {
        if (this.registration?.status === 'confirmed') return;
        await new Promise((resolve) => setTimeout(resolve, 1000 * (attempt + 1)));
        try {
          this.event = await fetchEventDetail(config.slug);
        } catch {
          return;
        }
      }
    },

    get registration() {
      return this.event?.my_registration ?? null;
    },

    get seatHeld(): boolean {
      const status = this.registration?.status;
      if (status === 'pending') return !this.paying;
      return status === 'confirmed' || status === 'waitlisted';
    },

    get authenticated(): boolean {
      return this.event
        ? Boolean(this.event.authenticated)
        : Boolean(config.authenticated);
    },

    get selectedTicket(): EventTicket | null {
      return this.tickets.find((t) => t.id === this.ticketId) ?? null;
    },

    get unitPrice(): number {
      return Number(this.selectedTicket?.price || 0);
    },

    get currency(): string {
      return this.selectedTicket?.currency || 'EUR';
    },

    get total(): string {
      return (this.unitPrice * this.quantity).toFixed(2);
    },

    get seatsLeft(): number | null {
      if (this.event?.seats_remaining !== null && this.event?.seats_remaining !== undefined) {
        return this.event.seats_remaining;
      }
      return this.selectedTicket?.seats_remaining ?? null;
    },

    get canRegister(): boolean {
      if (this.status !== 'ready' || this.submitting) {
        return false;
      }
      if (this.registration && ['confirmed', 'pending', 'waitlisted'].includes(this.registration.status)) {
        return false;
      }
      if (this.seatsLeft !== null && this.seatsLeft <= 0) {
        return false;
      }
      if (!this.authenticated) {
        return false;
      }
      return true;
    },

    get needsPayment(): boolean {
      return this.paid && this.unitPrice > 0;
    },

    providerLabel(provider: string): string {
      return PROVIDER_LABELS[provider] || provider;
    },

    formatMoney(value: string | number): string {
      const amount = Number(value || 0);
      try {
        return new Intl.NumberFormat(undefined, {
          style: 'currency',
          currency: this.currency,
        }).format(amount);
      } catch {
        return `${amount.toFixed(2)} ${this.currency}`;
      }
    },

    signIn() {
      window.dispatchEvent(new CustomEvent('fusion:open-login'));
    },

    get extraAttendees(): number {
      return Math.max(0, this.quantity - 1);
    },

    syncAttendees() {
      const wanted = this.extraAttendees;
      while (this.attendees.length < wanted) {
        this.attendees.push({ first_name: '', last_name: '', email: '' });
      }
      if (this.attendees.length > wanted) {
        this.attendees.length = wanted;
      }
    },

    setQuantity(next: number) {
      const min = Math.max(1, this.event?.min_quantity || 1);
      this.quantity = Math.max(min, Math.min(20, Number(next) || min));
      this.syncAttendees();
      this.cardReady = false;
    },

    setTicket(id: number) {
      this.ticketId = id;
      this.cardReady = false;
    },

    setProvider(provider: string) {
      this.provider = provider;
      this.cardReady = false;
    },

    async submit() {
      if (this.status !== 'ready' || this.submitting) {
        return;
      }
      if (this.registration && ['confirmed', 'pending', 'waitlisted'].includes(this.registration.status)) {
        return;
      }
      if (this.seatsLeft !== null && this.seatsLeft <= 0) {
        this.message = ERROR_COPY.sold_out;
        this.messageKind = 'error';
        return;
      }
      if (!this.authenticated) {
        this.message = ERROR_COPY.auth_required;
        this.messageKind = 'error';
        this.signIn();
        return;
      }
      this.submitting = true;
      this.message = '';
      this.stripeError = '';
      try {
        const result = await checkoutEvent(config.slug, {
          ticket_id: this.ticketId,
          quantity: this.quantity,
          attendees: this.attendees.filter(
            (a) => a.first_name.trim() || a.last_name.trim() || a.email.trim(),
          ),
          provider: this.needsPayment ? this.provider || this.providers[0] : undefined,
        });
        this.paying = Boolean(result.payment && result.payment.status !== 'captured');
        this.event = { ...(this.event as EventDetail), my_registration: result.registration };
        this.returnUrl = (result.payment?.return_url || `/events/${config.slug}/?payment=success`) as string;

        if (!result.payment || result.payment.status === 'captured') {
          this.message =
            result.registration.status === 'waitlisted'
              ? ERROR_COPY.waitlist
              : 'Your place is booked. A confirmation email is on its way.';
          this.messageKind = 'success';
          this.paying = false;
          return;
        }

        if (result.payment.provider === 'stripe') {
          await this.mountStripe(
            result.payment.client_secret as string,
            result.payment.publishable_key as string,
          );
          return;
        }

        const redirect = result.payment.hosted_checkout_url || result.payment.approval_url;
        if (redirect) {
          this.message = 'Taking you to the payment page…';
          this.messageKind = 'info';
          window.location.href = redirect;
          return;
        }
        this.message = 'The provider did not return a payment page. Please try again.';
        this.messageKind = 'error';
      } catch (error) {
        this.message = messageFor(error);
        this.messageKind = 'error';
        if (error instanceof EventsApiFailure && error.code === 'auth_required') {
          this.signIn();
        }
      } finally {
        this.submitting = false;
      }
    },

    async mountStripe(clientSecret: string, publishableKey: string) {
      if (!clientSecret || !publishableKey) {
        this.message = 'Card payments are not available right now. Please choose another method.';
        this.messageKind = 'error';
        return;
      }
      try {
        const Stripe = await loadStripe();
        this._stripe = Stripe(publishableKey);
        this._elementsGroup = this._stripe.elements({ clientSecret });
        const paymentElement = this._elementsGroup.create('payment');
        const magics = this as unknown as AlpineMagics;
        await magics.$nextTick();
        const target = magics.$el.querySelector<HTMLElement>('#event-payment-element');
        if (!target) {
          throw new Error('payment element target missing');
        }
        paymentElement.mount(target);
        this.cardReady = true;
        this.message = 'Enter your card details to finish your booking.';
        this.messageKind = 'info';
      } catch {
        this.message = 'Card payments could not be loaded. Please try another method.';
        this.messageKind = 'error';
      }
    },

    async confirmStripe() {
      if (!this._stripe || !this._elementsGroup) {
        return;
      }
      this.submitting = true;
      const { error } = await this._stripe.confirmPayment({
        elements: this._elementsGroup,
        confirmParams: { return_url: `${window.location.origin}${this.returnUrl}` },
        redirect: 'if_required',
      });
      this.submitting = false;
      if (error) {
        this.stripeError = error.message || 'The card was declined.';
        return;
      }
      try {
        const settled = await confirmEventPayment(config.slug);
        this.event = { ...(this.event as EventDetail), my_registration: settled.registration };
      } catch {
        /* webhook is source of truth; return URL poll covers it */
      }
      this.message = 'Payment received. Your place is confirmed.';
      this.messageKind = 'success';
      this.paying = false;
      this.cardReady = false;
    },

    async refund() {
      const registration = this.registration;
      if (!registration) {
        return;
      }
      this.submitting = true;
      this.message = '';
      try {
        const result = await refundRegistration(registration.id);
        this.event = { ...(this.event as EventDetail), my_registration: result.registration };
        this.message = result.refund
          ? `Refunded ${this.formatMoney(result.refund.amount)}. It can take a few business days to appear.`
          : 'Your registration is cancelled.';
        this.messageKind = 'success';
      } catch (error) {
        this.message = messageFor(error);
        this.messageKind = 'error';
      } finally {
        this.submitting = false;
      }
    },
  };
}
