import { test, describe } from 'node:test';
import {
  ISLANDS,
  ISLAND_NAMES,
  islandManifest,
} from '../src/islands/index.ts';

describe('island registry', () => {
  test('ISLANDS keeps the original five-island order and adds the rest after', () => {
    const names = ISLANDS.map(island => island.name);
    // The five original mount-order islands are a public contract (docs,
    // Django road mirror, E2E).  Islands added since must come AFTER them so
    // the shared lifecycle islands still mount first.
    const core = [
      'render-mode',
      'product-grid',
      'product-language-filter',
      'shop',
      'magnetic',
    ];
    const coreIndexes = core.map(name => names.indexOf(name));
    if (coreIndexes.some(index => index === -1)) {
      throw new Error(
        `ISLANDS is missing a core island: ${JSON.stringify(names)}`
      );
    }
    for (let i = 1; i < coreIndexes.length; i += 1) {
      if (coreIndexes[i] < coreIndexes[i - 1]) {
        throw new Error(
          `ISLANDS order is ${JSON.stringify(names)}, core islands must stay in order`
        );
      }
    }
    const additions = names.slice(core.length);
    for (const name of additions) {
      if (names.indexOf(name) < core.length) {
        throw new Error(
          `ISLANDS interleaves added island ${name} before the core five: ${JSON.stringify(names)}`
        );
      }
    }
    if (new Set(names).size !== names.length) {
      throw new Error(`ISLANDS has duplicate names: ${JSON.stringify(names)}`);
    }
  });

  test('ISLAND_NAMES matches ISLANDS.map(island => island.name)', () => {
    const expected = ISLANDS.map(island => island.name);
    if (JSON.stringify(ISLAND_NAMES) !== JSON.stringify(expected)) {
      throw new Error(
        `ISLAND_NAMES drift: ${JSON.stringify(ISLAND_NAMES)} vs ${JSON.stringify(expected)}`
      );
    }
  });

  test('each island has a non-empty name and data bind key', () => {
    for (const island of ISLANDS) {
      if (!island.name || typeof island.name !== 'string') {
        throw new Error(`island missing name: ${JSON.stringify(island)}`);
      }
      if (!island.data || typeof island.data !== 'string') {
        throw new Error(`island ${island.name} missing bind key`);
      }
    }
  });

  test('emits and listens are string arrays', () => {
    for (const island of ISLANDS) {
      const emits = Array.isArray(island.emits) ? island.emits : [];
      const listens = Array.isArray(island.listens) ? island.listens : [];
      for (const evt of emits) {
        if (typeof evt !== 'string') {
          throw new Error(
            `${island.name} emits non-string: ${JSON.stringify(evt)}`
          );
        }
      }
      for (const evt of listens) {
        if (typeof evt !== 'string') {
          throw new Error(
            `${island.name} listens non-string: ${JSON.stringify(evt)}`
          );
        }
      }
    }
  });

  test('shop island declares the cart event contract', () => {
    const shop = ISLANDS.find(island => island.name === 'shop');
    if (!shop) throw new Error('shop island not found');
    if (
      !shop.emits ||
      !shop.emits.includes('fusion:cart-changed')
    ) {
      throw new Error('shop island must emit fusion:cart-changed');
    }
    if (
      !shop.listens ||
      !shop.listens.includes('fusion:cart-changed')
    ) {
      throw new Error('shop island must listen to fusion:cart-changed');
    }
    if (
      !shop.listens ||
      !shop.listens.includes('fusion:navigated')
    ) {
      throw new Error('shop island must listen to fusion:navigated');
    }
  });

  test('manifest() serializes the public contract', () => {
    const manifest = islandManifest(ISLANDS);
    if (!Array.isArray(manifest)) throw new Error('manifest is not an array');
    for (const entry of manifest) {
      if (!entry.name || !entry.data) {
        throw new Error(
          `manifest entry missing name/data: ${JSON.stringify(entry)}`
        );
      }
      if (!Array.isArray(entry.emits))
        throw new Error(`manifest entry ${entry.name} emits not array`);
      if (!Array.isArray(entry.listens))
        throw new Error(`manifest entry ${entry.name} listens not array`);
    }
    const byName = new Map(manifest.map(e => [e.name, e]));
    for (const island of ISLANDS) {
      if (!byName.has(island.name))
        throw new Error(`manifest missing ${island.name}`);
    }
  });
});
