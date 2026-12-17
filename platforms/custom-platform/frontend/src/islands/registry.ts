/**
 * Island registry — the contract every page-level interactive component follows.
 *
 * An ISLAND is one Alpine component with a declared identity:
 *
 *   * `name`  — stable id, surfaced in markup as `data-island="<name>"`.
 *   * `data`  — the `Alpine.data('<data>', …)` key the markup binds with
 *               `x-data="<data>"` (config passed as the expression argument).
 *   * `emits` / `listens` — the document events that connect islands to each
 *               other and to the server-rendered road (`fusion:cart-changed`,
 *               `fusion:lang-changed`, …).
 *   * `register` — the Alpine.data() factory for this island.
 *
 * Why a registry instead of scattered `Alpine.data()` calls:
 *
 *   * One place to see every island, its bind key and its event contract —
 *     documented in docs/islands.md and asserted by the frontend unit tests.
 *   * The runtime (`initIslandRuntime`) marks hydrated roots with
 *     `data-island-ready="true"` and dispatches `fusion:island:ready`, so
 *     tests, E2E specs and other scripts can wait for a specific island —
 *     instead of guessing when Alpine finished walking the DOM.
 *   * HTMX swaps and history restores re-scan the document, so an island
 *     swapped in by a fragment navigation is marked exactly like one that was
 *     server-rendered.
 *
 * Alpine itself stays the runtime: islands are plain `Alpine.data()` factories
 * — the registry adds identity, observability and documentation, not a second
 * framework.
 */

/** Minimal structural type so this module does not depend on Alpine internals. */
export interface AlpineApi {
  /**
   * Register an Alpine component factory. The factory may accept an optional
   * config argument (the Alpine expression `x-data="foo(bar)"`) and returns
   * the component state object.
   */
  data<TState = unknown>(
    name: string,
    factory: (config?: unknown) => TState,
  ): void;
  initTree?(root: Element): void;
}

export interface IslandDefinition {
  /** Stable island name (matches `data-island="…"` in markup). */
  name: string;
  /** `Alpine.data()` key the markup binds with `x-data="<data>"`. */
  data: string;
  /** What the island is for — surfaced in the manifest / docs. */
  description?: string;
  /** Document-level events the island dispatches. */
  emits?: readonly string[];
  /** Document-level events the island reacts to. */
  listens?: readonly string[];
  /** Register this island's `Alpine.data()` factory. */
  register: (alpine: AlpineApi) => void;
}

/** Stable marker attribute: `data-island="shop"`. */
export const ISLAND_ATTR = 'data-island';
/** Set on an island root once its Alpine component has hydrated. */
export const ISLAND_READY_ATTR = 'data-island-ready';

declare global {
  interface Window {
    /** Island manifest for debugging / E2E (`window.__fusionIslands`). */
    __fusionIslands?: {
      names: string[];
      ready: string[];
      manifest: { name: string; data: string; emits: string[]; listens: string[] }[];
    };
  }
}

/** Serialize the island manifest (names, bind keys, event contract). */
export function islandManifest(islands: readonly IslandDefinition[]) {
  return islands.map((island) => ({
    name: island.name,
    data: island.data,
    emits: [...(island.emits ?? [])],
    listens: [...(island.listens ?? [])],
  }));
}

/**
 * Register every island's `Alpine.data()` factory. Called from the Alpine
 * entrypoint (src/alpine.js) before `Alpine.start()`.
 */
export function registerIslands(alpine: AlpineApi, islands: readonly IslandDefinition[]): void {
  for (const island of islands) {
    island.register(alpine);
  }
}

/** Mark one island root hydrated and announce it. */
function markReady(element: Element, name: string): void {
  if (element.getAttribute(ISLAND_READY_ATTR) === 'true') return;
  element.setAttribute(ISLAND_READY_ATTR, 'true');
  element.dispatchEvent(
    new CustomEvent('fusion:island:ready', {
      bubbles: true,
      detail: { name, element },
    }),
  );
}

/**
 * Observe island roots and announce hydration.
 *
 * Alpine hydrates asynchronously (mutation observer + microtask), so "ready"
 * is reported from a microtask after the element is present — close enough for
 * tests to await, far simpler than instrumenting Alpine internals.
 */
export function initIslandRuntime(
  islands: readonly IslandDefinition[],
  root: ParentNode = document,
): () => void {
  const names = new Set(islands.map((island) => island.name));
  if (typeof window !== 'undefined') {
    window.__fusionIslands = {
      names: [...names],
      ready: [],
      manifest: islandManifest(islands),
    };
  }

  const scan = (scope: ParentNode): void => {
    scope.querySelectorAll<HTMLElement>(`[${ISLAND_ATTR}]`).forEach((element) => {
      const name = element.getAttribute(ISLAND_ATTR) ?? '';
      if (!names.has(name)) return;
      queueMicrotask(() => {
        markReady(element, name);
        const state = window.__fusionIslands;
        if (state && !state.ready.includes(name)) state.ready.push(name);
      });
    });
  };

  scan(root);
  // Fragment swaps and SPA-style navigations bring new roots into the DOM.
  const rescan = (): void => scan(document);
  document.addEventListener('htmx:afterSwap', rescan);
  document.addEventListener('htmx:historyRestore', rescan);
  document.addEventListener('fusion:navigated', rescan);

  return () => {
    document.removeEventListener('htmx:afterSwap', rescan);
    document.removeEventListener('htmx:historyRestore', rescan);
    document.removeEventListener('fusion:navigated', rescan);
  };
}
