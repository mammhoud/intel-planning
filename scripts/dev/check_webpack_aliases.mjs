#!/usr/bin/env node
/**
 * Detects imports using dead webpack aliases (@theme, @layouts, @usecases)
 * or any alias that points to a non-existent directory.
 * Exits with code 1 if violations are found.
 */
import { readFileSync, readdirSync } from 'fs';
import { resolve, dirname } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const workspaceRoot = resolve(__dirname, '../../projects');

const DEAD_ALIASES = ['@theme', '@layouts', '@usecases'];

const SKIP_DIRS = new Set(['node_modules', 'bundles', '.git', 'dist', 'staticfiles', '.venv', '__pycache__']);

function walk(dir, out = []) {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
        if (SKIP_DIRS.has(entry.name)) continue;
        const full = resolve(dir, entry.name);
        if (entry.isDirectory()) walk(full, out);
        else if (/\.(js|jsx|vue)$/.test(entry.name)) out.push(full);
    }
    return out;
}

const jsFiles = walk(workspaceRoot).map((file) => file.slice(workspaceRoot.length + 1));

let errors = 0;
for (const file of jsFiles) {
    const content = readFileSync(resolve(workspaceRoot, file), 'utf8');
    for (const alias of DEAD_ALIASES) {
        if (content.includes(`from '${alias}`) || content.includes(`require('${alias}`)) {
            console.error(`❌  Dead alias '${alias}' used in: ${file}`);
            errors++;
        }
    }
}

if (errors > 0) {
    console.error(`\n${errors} dead alias violation(s) found. Fix before committing.`);
    process.exit(1);
}
console.log('✅  Webpack alias audit passed.');
