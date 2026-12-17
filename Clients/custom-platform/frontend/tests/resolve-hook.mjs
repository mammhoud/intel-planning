/**
 * Test-only ESM resolve hook for `node --test`.
 *
 * `src/` is authored for Vite/Astro, which resolve two things Node's ESM
 * resolver does not:
 *
 *   1. the `@/` path alias (tsconfig `paths: { "@/*": ["src/*"] }`), and
 *   2. extensionless relative specifiers (`./registry` → `./registry.ts`).
 *
 * So a test that imports a `src/` module directly fails with
 * `ERR_MODULE_NOT_FOUND` even though `astro check` and `astro build` are happy.
 * This hook repairs both cases for the test run only — the bundler path is
 * untouched, and nothing is rewritten on disk.
 *
 * A third Vite-ism needs repairing at load time: `import.meta.env` is injected
 * statically by Vite, so under bare Node `lib/site.ts`, `lib/api.ts` and
 * `lib/store/index.ts` throw `Cannot read properties of undefined`. The `load`
 * hook below prepends a one-line shim to `src/` modules so those reads yield
 * `undefined` instead of crashing. `import.meta` is extensible, so the
 * assignment is legal.
 *
 * Registered by `tests/loader.mjs`; see the `test` script in package.json.
 */
import { existsSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';

/** `<root>/src/` — the target of the `@/` alias. */
const SRC = new URL('../src/', import.meta.url);

/** Extension candidates, in the order the bundler would try them. */
const CANDIDATES = ['.ts', '.tsx', '.js', '.mjs', '/index.ts', '/index.js'];

/** The first existing path for an extensionless base path, or `null`. */
function firstExisting(basePath) {
  if (existsSync(basePath)) return basePath;
  for (const suffix of CANDIDATES) {
    const candidate = `${basePath}${suffix}`;
    if (existsSync(candidate)) return candidate;
  }
  return null;
}

/** Vite injects `import.meta.env`; Node does not. Give it an empty object. */
const ENV_SHIM = 'import.meta.env ??= {};\n';

/** True for modules inside this project's `src/` tree. */
function isSrcModule(url) {
  return url.startsWith(SRC.href);
}

/** Prepend the `import.meta.env` shim to every `src/` module. */
export async function load(url, context, nextLoad) {
  const result = await nextLoad(url, context);
  if (!isSrcModule(url) || result.source == null) return result;
  const source =
    typeof result.source === 'string'
      ? result.source
      : Buffer.from(result.source).toString('utf8');
  return { ...result, source: ENV_SHIM + source };
}

export async function resolve(specifier, context, nextResolve) {
  // `@/lib/api` → <root>/src/lib/api(.ts|.js|/index.ts)
  if (specifier.startsWith('@/')) {
    const found = firstExisting(fileURLToPath(new URL(specifier.slice(2), SRC)));
    if (found) return { url: pathToFileURL(found).href, shortCircuit: true };
  }

  // `./registry` → `./registry.ts`, one level up included.
  if (specifier.startsWith('./') || specifier.startsWith('../')) {
    const parent = context.parentURL;
    if (parent) {
      const found = firstExisting(fileURLToPath(new URL(specifier, parent)));
      if (found) return { url: pathToFileURL(found).href, shortCircuit: true };
    }
  }

  // Anything else (bare specifiers, real extensions) is Node's business.
  return nextResolve(specifier, context);
}
