/// <reference types="astro/client" />

import type { ComponentAssetMap } from '@fusion/component-loader';
import type { FusionSkeletonBridge, SkeletonManifest } from '@fusion/skeleton';

interface ToastStore {
  visible: boolean;
  message: string;
  variant: 'success' | 'error' | 'info' | 'warning';
  show?: (message: string, variant?: 'success' | 'error' | 'info' | 'warning', duration?: number) => void;
}

interface ProjectToastState {
  items: {
    id: string;
    message: string;
    kind: 'info' | 'success' | 'error';
  }[];
}

declare global {
  interface ImportMetaEnv {
    readonly PUBLIC_FUSION_API_URL?: string;
    readonly PUBLIC_BUILD_API_URL?: string;
  }

  interface Window {
    htmx?: unknown;
    /** Loose Redux store surface used by existing inline handlers. Kept
    //    deliberately broad so the Astro shell compiles even when the project's
    //    own slice shapes drift from this ambient declaration. */
    __reduxStore?: {
      getState: () => unknown;
      dispatch: (action: unknown) => unknown;
      subscribe: (listener: () => void) => () => void;
    };
    /** Redux-powered toast helper. */
    __showToast?: (message: string, variant?: 'success' | 'error' | 'info' | 'warning') => void;
    Alpine?: {
      store(name: string, value?: unknown): unknown;
      store(name: 'toast'): ToastStore;
    } & Record<string, unknown>;
    gtag?: (...args: unknown[]) => void;
    /** Skeleton manifest injected by `{% fusion_page_skeleton %}`. */
    __FUSION_SKELETON_MANIFEST__?: SkeletonManifest;
    /** Live skeleton bridge instance exposed for HTMX swaps/debugging. */
    __fusionSkeletonBridge?: FusionSkeletonBridge;
    /** Component asset map injected by `{% fusion_component_assets_json %}`. */
    __FUSION_COMPONENT_ASSETS__?: ComponentAssetMap;
    /** Headless allauth login/session endpoints injected by LoginModal. */
    __FUSION_AUTH?: {
      login: string;
      session: string;
      csrf: string;
      ensureCsrfToken: () => Promise<string>;
      apiBase: string;
      providers: { id: string; label: string; icon: string }[];
    };
  }
}

export {};
