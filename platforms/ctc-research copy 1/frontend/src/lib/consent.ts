/**
 * Consent — one place that remembers what the visitor allowed.
 *
 * Third-party scripts (the chat widget today; analytics later) must never
 * load before an explicit choice. The choice is stored locally and announced
 * with a `ctc:consent` window event so already-open components can react.
 *
 * The cookie banner writes through this module (`accept-cookies`), and the
 * chat bubble reads from it, so the two can never disagree.
 */

export const CONSENT_STORAGE_KEY = 'ctc_consent';

export type ConsentChoice = 'accepted' | 'declined';
export type ConsentState = ConsentChoice | null;

export const CONSENT_EVENT = 'ctc:consent';

/** The stored choice, or `null` when the visitor has not decided yet. */
export function getConsent(): ConsentState {
  if (typeof window === 'undefined') return null;
  try {
    const stored = window.localStorage.getItem(CONSENT_STORAGE_KEY);
    return stored === 'accepted' || stored === 'declined' ? stored : null;
  } catch {
    // Storage blocked (private mode, hardened browser): treat as undecided.
    return null;
  }
}

/** True only for an explicit acceptance. */
export function hasThirdPartyConsent(): boolean {
  return getConsent() === 'accepted';
}

/** Record a choice and notify listeners. */
export function setConsent(choice: ConsentChoice): void {
  if (typeof window === 'undefined') return;
  try {
    window.localStorage.setItem(CONSENT_STORAGE_KEY, choice);
  } catch {
    // Without storage the choice lasts for this page view only.
  }
  window.dispatchEvent(new CustomEvent<ConsentChoice>(CONSENT_EVENT, { detail: choice }));
}

/**
 * Run `callback` once consent is accepted.
 *
 * Returns `true` when the callback ran immediately (consent already given), so
 * callers can skip prompting. When the visitor previously declined, nothing is
 * registered and `false` comes back.
 */
export function onThirdPartyConsent(callback: () => void): boolean {
  if (typeof window === 'undefined') return false;
  if (hasThirdPartyConsent()) {
    callback();
    return true;
  }
  if (getConsent() === 'declined') return false;
  const handler = (event: Event) => {
    const choice = (event as CustomEvent<ConsentChoice>).detail;
    if (choice !== 'accepted') return;
    window.removeEventListener(CONSENT_EVENT, handler);
    callback();
  };
  window.addEventListener(CONSENT_EVENT, handler);
  return false;
}
