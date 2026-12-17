/**
 * Islands entry — every page-level interactive component in ONE registry.
 *
 * `ISLANDS` is the canonical list: name, Alpine bind key, event contract and
 * registration function. `src/alpine.js` (the Astro Alpine entrypoint) calls
 * {@link registerAll}; the Django road mounts the same components inline in
 * `pages/base.html` (documented per island).
 *
 * The runtime marks hydrated roots with `data-island-ready="true"` and
 * dispatches `fusion:island:ready`, re-scanning after HTMX swaps and fragment
 * navigations — so an island delivered by a fragment is observable exactly
 * like one that was server-rendered.
 *
 * See docs/islands.md for the author guide.
 */
// Explicit extensions are required for the two consumers that read these
// modules without a bundler: `node --test tests/islands.test.mjs` imports this
// file directly (Node's ESM resolver does not infer extensions), and
// astro/tsconfigs/base already sets `allowImportingTsExtensions` +
// `noEmit`, so `.ts` specifiers type-check cleanly.
import type { AlpineApi, IslandDefinition } from './registry.ts';
import { islandManifest, initIslandRuntime, registerIslands } from './registry.ts';
import { eventCheckoutIsland, eventIndexIsland } from './events.js';
import { magneticIsland } from './magnetic.js';
import { initStaggerCleanup } from './motion.js';
import { productGridIsland } from './product-grid.js';
import { productLanguageFilterIsland } from './product-language-filter.js';
import { renderModeIsland } from './render-mode.js';
import { shopIsland } from './shop.js';
import { registerLoginModal } from './login.ts';

/** @type {import('./registry.ts').IslandDefinition} */
export const loginModalIsland = {
  name: 'login-modal',
  data: 'loginModal',
  description: 'Shared Sign in dialog (header trigger + checkout auth wall).',
  emits: [],
  listens: ['fusion:open-login'],
  register(alpine: AlpineApi) {
    registerLoginModal(alpine);
  },
};

/** Every island on this site, in mount order. */
export const ISLANDS: IslandDefinition[] = [
  renderModeIsland as IslandDefinition,
  productGridIsland as IslandDefinition,
  productLanguageFilterIsland as IslandDefinition,
  shopIsland as IslandDefinition,
  eventIndexIsland as IslandDefinition,
  eventCheckoutIsland as IslandDefinition,
  magneticIsland as IslandDefinition,
  loginModalIsland as IslandDefinition,
];

/** Island names (`data-island="…"` values) — used by docs, tests and E2E. */
export const ISLAND_NAMES: string[] = ISLANDS.map((island) => island.name);

let teardown: (() => void) | null = null;

/**
 * Register every island's Alpine.data() factory and start the runtime.
 * Called once from the Alpine entrypoint, before `Alpine.start()`.
 */
export function registerAll(alpine: AlpineApi, islands: IslandDefinition[] = ISLANDS): void {
  registerIslands(alpine, islands);
  initStaggerCleanup();
  teardown = initIslandRuntime(islands);
}

/** Stop the runtime (tests / HMR). */
export function stopIslandRuntime(): void {
  if (teardown) {
    teardown();
    teardown = null;
  }
}

export { islandManifest, initIslandRuntime, registerIslands };
export type { AlpineApi, IslandDefinition };
