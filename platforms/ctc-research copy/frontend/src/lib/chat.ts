/**
 * Chat widget — one provider selected by one env var, everything else listed.
 *
 * Nothing loads until the visitor accepts third-party cookies (see
 * `lib/consent.ts`), and nothing loads at all when `PUBLIC_CHAT_PROVIDER` is
 * unset — the default. That keeps a medical-research site from shipping an
 * unrequested third-party request on first paint.
 *
 * Choose with `PUBLIC_CHAT_PROVIDER` (in `frontend/.env` or the build env):
 *
 *   PUBLIC_CHAT_PROVIDER=tawk      ← default recommendation (free/unlimited)
 *   PUBLIC_CHAT_PROVIDER=crisp
 *   PUBLIC_CHAT_PROVIDER=chatwoot
 *   PUBLIC_CHAT_PROVIDER=intercom
 *   PUBLIC_CHAT_PROVIDER=zendesk
 *
 * Provider matrix (all five are wired below; only the env vars differ):
 *
 * | Provider | Cost | Credentials | Notes |
 * |---|---|---|---|
 * | **Tawk.to** | Free, unlimited agents | `PUBLIC_TAWK_PROPERTY_ID`, `PUBLIC_TAWK_WIDGET_ID` | Recommended default. Hosted only. |
 * | **Crisp** | Flat monthly plan | `PUBLIC_CRISP_WEBSITE_ID` | Small teams; strong EU presence. |
 * | **Chatwoot** | Open source, self-hostable | `PUBLIC_CHATWOOT_URL` (+ optional `PUBLIC_CHATWOOT_WEBSITE_TOKEN`) | Use when data must stay on your infrastructure. |
 * | **Intercom** | Paid | `PUBLIC_INTERCOM_APP_ID` | Product tours + chat; heavier script. |
 * | **Zendesk** | Paid | `PUBLIC_ZENDESK_KEY` | Best when support already runs in Zendesk. |
 *
 * The alternative providers stay configured (not commented out) so switching
 * is one env var, not a code change.
 */

import { hasThirdPartyConsent, setConsent } from './consent';

type Env = Record<string, string | undefined>;

export type ChatProviderId = 'tawk' | 'crisp' | 'chatwoot' | 'intercom' | 'zendesk';

interface ChatProviderDefinition {
  /** Shown in the consent prompt: the visitor must know who is loaded. */
  label: string;
  /** Where an operator gets the credentials. */
  docs: string;
  /** Env vars this provider needs. */
  env: readonly string[];
  /** Injects the vendor snippet. Only ever called after consent. */
  load: (env: Env) => void;
}

const env = (import.meta.env ?? {}) as unknown as Env;

function appendScript(src: string, attributes: Record<string, string> = {}): HTMLScriptElement {
  const script = document.createElement('script');
  script.src = src;
  script.async = true;
  for (const [key, value] of Object.entries(attributes)) script.setAttribute(key, value);
  document.head.appendChild(script);
  return script;
}

export const CHAT_PROVIDERS: Record<ChatProviderId, ChatProviderDefinition> = {
  tawk: {
    label: 'Tawk.to',
    docs: 'https://dashboard.tawk.to/',
    env: ['PUBLIC_TAWK_PROPERTY_ID', 'PUBLIC_TAWK_WIDGET_ID'],
    load: (e) => {
      const property = e.PUBLIC_TAWK_PROPERTY_ID;
      const widget = e.PUBLIC_TAWK_WIDGET_ID || 'default';
      if (!property) return;
      appendScript(`https://embed.tawk.to/${property}/${widget}`, {
        charset: 'UTF-8',
        crossorigin: '*',
      });
    },
  },

  crisp: {
    label: 'Crisp',
    docs: 'https://app.crisp.chat/settings/website/',
    env: ['PUBLIC_CRISP_WEBSITE_ID'],
    load: (e) => {
      const websiteId = e.PUBLIC_CRISP_WEBSITE_ID;
      if (!websiteId) return;
      const w = window as unknown as { $crisp?: unknown[]; CRISP_WEBSITE_ID?: string };
      w.$crisp = [];
      w.CRISP_WEBSITE_ID = websiteId;
      appendScript('https://client.crisp.chat/l.js');
    },
  },

  chatwoot: {
    label: 'Chatwoot',
    docs: 'https://www.chatwoot.com/docs/product/channels/live-chat/create-website-channel',
    env: ['PUBLIC_CHATWOOT_URL', 'PUBLIC_CHATWOOT_WEBSITE_TOKEN'],
    load: (e) => {
      const baseUrl = (e.PUBLIC_CHATWOOT_URL || '').replace(/\/+$/, '');
      if (!baseUrl) return;
      const token = e.PUBLIC_CHATWOOT_WEBSITE_TOKEN || '';
      const w = window as unknown as {
        chatwootSettings?: Record<string, unknown>;
        chatwootSDK?: { run: (options: Record<string, string>) => void };
      };
      w.chatwootSettings = { hideMessageBubble: false, position: 'right', locale: 'en' };
      // The official loader: defines window.chatwootSDK, then boots it.
      const loader = document.createElement('script');
      loader.textContent = `(function(d,t){var BASE_URL="${baseUrl}";var g=d.createElement(t),s=d.getElementsByTagName(t)[0];g.src=BASE_URL+"/packs/widget.js";g.defer=true;g.async=true;s.parentNode.insertBefore(g,s);})(document,"script");`;
      document.head.appendChild(loader);
      const boot = document.createElement('script');
      boot.textContent = `window.addEventListener('chatwoot:ready',function(){window.chatwootSDK.run({websiteToken:'${token}',baseUrl:'${baseUrl}'});});`;
      document.head.appendChild(boot);
    },
  },

  intercom: {
    label: 'Intercom',
    docs: 'https://app.intercom.com/',
    env: ['PUBLIC_INTERCOM_APP_ID'],
    load: (e) => {
      const appId = e.PUBLIC_INTERCOM_APP_ID;
      if (!appId) return;
      const w = window as unknown as { intercomSettings?: Record<string, unknown> };
      w.intercomSettings = { app_id: appId };
      appendScript(`https://widget.intercom.io/widget/${appId}`);
    },
  },

  zendesk: {
    label: 'Zendesk',
    docs: 'https://support.zendesk.com/hc/en-us/articles/4408821324826',
    env: ['PUBLIC_ZENDESK_KEY'],
    load: (e) => {
      const key = e.PUBLIC_ZENDESK_KEY;
      if (!key) return;
      appendScript(`https://static.zdassets.com/ekr/snippet.js?key=${key}`, {
        id: 'ze-snippet',
      });
    },
  },
};

/** The provider named by `PUBLIC_CHAT_PROVIDER`, or `null` when chat is off. */
export function resolveChatProvider(): ChatProviderId | null {
  const requested = (env.PUBLIC_CHAT_PROVIDER || '').trim().toLowerCase();
  if (requested in CHAT_PROVIDERS) return requested as ChatProviderId;
  return null;
}

/** Load the configured widget. Idempotent; a no-op without consent. */
export function loadChatWidget(): void {
  const provider = resolveChatProvider();
  if (!provider) return;
  if (!hasThirdPartyConsent()) return;
  if (typeof document === 'undefined') return;
  if (document.querySelector('[data-chat-widget-loaded]')) return;
  document.documentElement.setAttribute('data-chat-widget-loaded', provider);
  CHAT_PROVIDERS[provider].load(env);
}

/**
 * The bubble's behaviour: a consent prompt first, then the vendor widget.
 *
 * Our launcher disappears once the vendor UI is live so the visitor never
 * sees two chat buttons.
 */
export function chatBubble(config: { label: string }) {
  return {
    label: config.label,
    open: false,
    started: false,
    declined: false,

    toggle(): void {
      this.open = !this.open;
      if (this.open) {
        const magics = this as unknown as { $nextTick: (cb?: () => void) => Promise<void> };
        void magics.$nextTick(() => {
          document.getElementById('chat-bubble-start')?.focus();
        });
      }
    },

    close(): void {
      this.open = false;
    },

    /** Accept third-party cookies and load the widget. */
    start(): void {
      setConsent('accepted');
      loadChatWidget();
      this.started = true;
      this.open = false;
    },

    /** Remember a refusal; the button stays available for a later change. */
    decline(): void {
      setConsent('declined');
      this.declined = true;
      this.open = false;
    },
  };
}
