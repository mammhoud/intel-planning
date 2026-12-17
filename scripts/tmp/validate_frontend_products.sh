#!/usr/bin/env bash
set -e
cd /home/structa.cloud

echo '════════ structa-landing frontend: check ════════'
cd projects/structa/landi/frontend
npm run check 2>&1 | grep -E 'error|Result|Error|Found' | head -15 || true
echo '── astro build products page ──'
npx astro build 2>&1 | tail -4 || true

echo '════════ structa frontend: check ════════'
cd /home/structa.cloud/projects/structa/structa-lms/frontend
npm run check 2>&1 | grep -E 'error|Result|Error|Found' | head -15 || true

echo '════════ structa-landing frontend unit tests (store) ════════'
cd /home/structa.cloud/projects/structa/landi/frontend
npm test 2>&1 | grep -E 'Tests:|Test Files|passed|failed' | head -8 || true
