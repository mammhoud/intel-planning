#!/bin/bash
cd /home/structa.cloud

echo "=== 1. Exact marker scan (templates + astro, both projects) ==="
grep -rn "PUBLIC CATALOG\|learning-hero\|LEARNING" \
  projects/structa/landi/backend/apps --include='*.html' 2>/dev/null | grep -v migrations | head -15
echo "--- structa backend ---"
grep -rn "PUBLIC CATALOG\|learning-hero\|LEARNING\|catalog" \
  projects/structa/structa-lms/backend/apps --include='*.html' 2>/dev/null | grep -v migrations | head -15

echo
echo "=== 2. structa-landing home partial (page_content.html) learning bits ==="
grep -n "LEARNING\|learning\|catalog\|teaser\|hero" \
  projects/structa/landi/backend/apps/pages/templates/pages/partials/page_content.html 2>/dev/null | head -12

echo
echo "=== 3. structa home template candidates ==="
find projects/structa/structa-lms/backend/apps -path '*templates*home*' -name '*.html' 2>/dev/null | head -10
find projects/structa/structa-lms/backend -name 'home.html' -o -name 'home*.html' 2>/dev/null | grep -v migrations | head -8

echo
echo "=== 4. structa-landing index.astro home sections (kicker markers) ==="
grep -noE "tag-marker[^>]*>[^<]*" projects/structa/landi/frontend/src/pages/index.astro 2>/dev/null | head -12
echo "--- structa index.astro ---"
grep -noE "tag-marker[^>]*>[^<]*" projects/structa/structa-lms/frontend/src/pages/index.astro 2>/dev/null | head -12

echo
echo "=== 5. structa frontend home learning references ==="
grep -rn "learning\|Learning\|catalog\|Catalog" projects/structa/structa-lms/frontend/src/pages/index.astro 2>/dev/null | head -10

echo
echo "DONE"
