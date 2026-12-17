#!/bin/bash
cd /home/structa.cloud

echo "=== 1. .gitignore .env patterns ==="
grep -nE '^\\.env|env' .gitignore projects/.gitignore 2>/dev/null | head -12

echo
echo "=== 2. Makefile env loading + ports (landing/structa/operit-pro/cloud/dev/standard/client) ==="
for f in \
  projects/structa/landi/Makefile \
  projects/structa/structa-lms/Makefile \
  projects/operit/operit-pro/Makefile \
  projects/operit/operit-cloud/Makefile \
  projects/operit/operit-dev/Makefile \
  projects/operit/operit-standard/Makefile \
  projects/operit/operit-client/Makefile \
  projects/operit/Makefile; do
  echo "--- $f"
  grep -nE 'include \.env|set -a|\. \./\.env|export |--port|PORT=|port *[:=] *[0-9]+|432[0-9]|807[0-9]|876[0-9]|142[01]' "$f" 2>/dev/null | head -8
done

echo
echo "=== 3. tauri.conf.json ports (dev/standard/client) ==="
for f in projects/operit/operit-dev/src-tauri/tauri.conf.json \
         projects/operit/operit-standard/src-tauri/tauri.conf.json \
         projects/operit/operit-client/src-tauri/tauri.conf.json; do
  echo "--- $f"
  grep -nE '"port"|beforeDevCommand|devUrl|frontendDist' "$f" 2>/dev/null | head -6
done

echo
echo "=== 4. existing .env content shape (non-secret keys only) ==="
for f in projects/operit/operit-dev/.env projects/operit/operit-standard/.env; do
  echo "--- $f"
  grep -oE '^[A-Z_0-9]+=' "$f" 2>/dev/null | head -10
done

echo
echo "=== 5. next-legacy scripts ==="
python3 -c "
import json
d = json.load(open('projects/structa/structa-lms/frontend-next-legacy/package.json'))
print(json.dumps(d.get('scripts', {}), indent=1))
" 2>/dev/null

echo
echo "DONE"
