/**
 * Login modal island — the shared Sign in dialog.
 *
 * Registered via the island registry (src/islands/index.ts) so it is
 * available as `x-data="loginModal()"` on LoginModal.astro. The modal
 * element itself is server-rendered by LoginModal.astro (not `data-island`
 * because it is not an independently-observed interactive region — it is a
 * UI widget that happens to be Alpine-driven); only the Alpine.data key is
 * registered here.
 */
import type { AlpineApi } from './registry.ts';

interface LoginModalState {
  open: boolean;
  email: string;
  password: string;
  loading: boolean;
  error: string;
  providers: Array<{ id: string; label: string }>;
  mfa: boolean;
  mfaCode: string;
  mfaTypes: string[];
  mfaLoading: boolean;
  submit(): Promise<void>;
  submitMfa(): Promise<void>;
  cancelMfa(): void;
  finishSignIn(): void;
  social(provider: string): void;
}

function csrfToken(): string {
  return decodeURIComponent(document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] || '');
}

/** Allauth stages a second step (2FA / email verification) as a 401 with flows. */
function stagedFlow(data: unknown): string {
  const flows = (data as { data?: { flows?: Array<{ id?: string }> } })?.data?.flows;
  return Array.isArray(flows) ? String(flows[0]?.id ?? '') : '';
}

declare global {
  interface Window {
    __FUSION_AUTH?: {
      login: string;
      mfaAuthenticate?: string;
      providers: Array<{ id: string; label: string }>;
    };
  }
}

export function registerLoginModal(alpine: AlpineApi): void {
  alpine.data('loginModal', (): LoginModalState => ({
    open: false,
    email: '',
    password: '',
    loading: false,
    error: '',
    providers: window.__FUSION_AUTH?.providers ?? [],
    mfa: false,
    mfaCode: '',
    mfaTypes: [],
    mfaLoading: false,
    async submit() {
      this.loading = true;
      this.error = '';
      try {
        const loginUrl = window.__FUSION_AUTH?.login;
        if (!loginUrl) {
          this.error = 'Sign-in is not configured.';
          return;
        }
        const res = await fetch(loginUrl, {
          method: 'POST',
          credentials: 'include',
          headers: {
            'Content-Type': 'application/json',
            Accept: 'application/json',
            'X-CSRFToken': csrfToken(),
          },
          body: JSON.stringify({ email: this.email, password: this.password }),
        });
        if (res.status === 200 || res.status === 201) {
          this.finishSignIn();
          return;
        }

        const data = await res.json().catch(() => ({}));
        const flows = (data as { data?: { flows?: Array<{ id?: string; is_pending?: boolean; types?: string[] }> } })?.data?.flows;
        const mfaFlow = Array.isArray(flows)
          ? flows.find((f) => f?.id === 'mfa_authenticate' && f?.is_pending)
          : undefined;
        if (mfaFlow) {
          this.mfa = true;
          this.mfaTypes = Array.isArray(mfaFlow.types) ? mfaFlow.types : [];
          this.mfaCode = '';
          this.error = '';
          this.loading = false;
          return;
        }
        const flow = Array.isArray(flows) ? String(flows[0]?.id ?? '') : '';
        if (flow) {
          this.error = 'Your account needs one more verification step — continuing to secure sign-in…';
          const next = encodeURIComponent(location.pathname + location.search);
          setTimeout(() => {
            location.href = '/accounts/login/?next=' + next;
          }, 900);
          this.loading = false;
          return;
        }
        const errors = data?.errors ?? [];
        this.error = errors.map((e: { message: string }) => e.message).join(' ') || 'Sign-in failed. Check your email and password.';
      } catch {
        this.error = 'Network error. Please try again.';
      } finally {
        this.loading = false;
      }
    },
    async submitMfa() {
      this.mfaLoading = true;
      this.error = '';
      try {
        const url = window.__FUSION_AUTH?.mfaAuthenticate;
        if (!url) {
          this.error = 'MFA is not configured.';
          return;
        }
        const res = await fetch(url, {
          method: 'POST',
          credentials: 'include',
          headers: {
            'Content-Type': 'application/json',
            Accept: 'application/json',
            'X-CSRFToken': csrfToken(),
          },
          body: JSON.stringify({ code: this.mfaCode }),
        });
        if (res.status === 200 || res.status === 201) {
          this.mfa = false;
          this.mfaCode = '';
          this.mfaTypes = [];
          this.finishSignIn();
          return;
        }
        const data = await res.json().catch(() => ({}));
        const errors = data?.errors ?? [];
        this.error = errors.map((e: { message: string }) => e.message).join(' ') || 'Verification failed. Check your code.';
      } catch {
        this.error = 'Network error. Please try again.';
      } finally {
        this.mfaLoading = false;
      }
    },
    cancelMfa() {
      this.mfa = false;
      this.mfaCode = '';
      this.mfaTypes = [];
      this.error = '';
    },
    finishSignIn() {
      this.open = false;
      this.email = '';
      this.password = '';
      window.__showToast?.('Signed in. Welcome back!', 'success');
      const next = new URLSearchParams(location.search).get('next') || '';
      const target = next.startsWith('/') && !next.startsWith('//') ? next : '';
      setTimeout(() => {
        if (target) location.href = target;
        else location.reload();
      }, 700);
    },
    social(provider: string) {
      const next = encodeURIComponent(window.location.pathname + window.location.search);
      window.location.href = '/accounts/' + encodeURIComponent(provider) + '/login/?next=' + next;
    },
  }));
}
