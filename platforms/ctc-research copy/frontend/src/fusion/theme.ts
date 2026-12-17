/**
 * Theme binding — structa.
 *
 * Replaces the missing `@fusion/modules/theme` package with a project-local
 * theme helper that keeps the client-side theme (light/dark/system) in sync
 * with the static assets and the Header toggle already shipped in this
 * project. Keeps the previous public surface so imports from
 * `src/fusion/index.ts` keep compiling.
 */

/* ------------------------------------------------------------------ */
/* Storage key — matches the existing theme cookies/local storage used   */
/* by the project's theme toggle and static CSS.                        */
/* ------------------------------------------------------------------ */

const STORAGE_KEY = 'fusion-theme';

/* ------------------------------------------------------------------ */
/* Theme manager — bridges the browser's `prefers-color-scheme` media   */
/* query with a localStorage preference and a tiny set of DOM/CSS hooks  */
/* so the Header toggle and the project's static theme can stay in sync. */
/* ------------------------------------------------------------------ */

export type ThemeName = 'light' | 'dark' | 'system';

function applyTheme(name: ThemeName, persist = true): void {
  if (persist) {
    try {
      localStorage.setItem(STORAGE_KEY, name);
    } catch {
      // localStorage may be blocked in some restrictive environments.
    }
  }

  const resolved =
    name === 'system'
      ? window.matchMedia('(prefers-color-scheme: dark)').matches
        ? 'dark'
        : 'light'
      : name;

  if (typeof document === 'undefined') return;

  document.documentElement.classList.remove('theme-light', 'theme-dark');
  document.documentElement.classList.add(`theme-${resolved}`);
  document.documentElement.setAttribute('data-theme', resolved);
}

export interface ThemeManager {
  name: ThemeName;
  set(theme: ThemeName): void;
  subscribe(onChange: (name: ThemeName) => void): void;
  destroy(): void;
}

export function createTheme(options?: { storageKey?: string }): ThemeManager {
  const key = options?.storageKey ?? STORAGE_KEY;
  let storedName: ThemeName = 'system';

  try {
    const value = localStorage.getItem(key);
    if (value === 'light' || value === 'dark' || value === 'system') storedName = value;
  } catch {
    // ignore
  }

  const subscriptions = new Set<(name: ThemeName) => void>();

  applyTheme(storedName, false);

  const manager: ThemeManager = {
    get name() {
      return storedName;
    },
    set(theme) {
      storedName = theme;
      applyTheme(theme);
      subscriptions.forEach((fn) => fn(theme));
    },
    subscribe(onChange) {
      subscriptions.add(onChange);
      return {
        unsubscribe() {
          subscriptions.delete(onChange);
        },
      };
    },
    destroy() {
      subscriptions.clear();
    },
  };

  return manager;
}

export const theme = createTheme({ storageKey: 'fusion-theme' });

export function syncThemeToRedux(): void {
  // Keep the previous store-sync behaviour without the missing @fusion
  // module. If the project Redux store is present, dispatch the theme
  // change through it; otherwise ignore it gracefully.
  const store =
    (globalThis as unknown as { __reduxStore?: { dispatch: (action: unknown) => void } }).__reduxStore;
  if (store) {
    store.dispatch({ type: 'site/setTheme', payload: theme.name });
  }
}

theme.subscribe(() => {
  syncThemeToRedux();
});

syncThemeToRedux();
