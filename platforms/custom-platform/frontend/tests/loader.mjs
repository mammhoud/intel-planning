/**
 * Loader entry for `node --test` (see the `test` script in package.json).
 *
 * Node only exposes module customization hooks from a registered module, so
 * this thin entry registers {@link ./resolve-hook.mjs}. Keep it first on the
 * command line:
 *
 *   node --import ./tests/loader.mjs --test tests/*.test.mjs
 */
import { register } from 'node:module';

register('./resolve-hook.mjs', import.meta.url);
