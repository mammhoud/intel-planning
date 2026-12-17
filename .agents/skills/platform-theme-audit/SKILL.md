---
name: platform-theme-audit
description: Verify that Clients/platform still renders the Lexend template design from platform/assets/theme — palette, typeface, radius, button and card geometry — and report drift instead of guessing. Use after touching platform tokens, fonts, globals.css, or any component that hardcodes a color, font or radius.
---

# Platform theme audit (Lexend clone)

`Clients/platform` wears the **Lexend** template (UniStudio) kept at
`Clients/platform/assets/theme/`. The theme is the source of truth for design;
the app is the clone. Audit the clone against the source, never against memory.

## Source of truth

| What | Where |
|---|---|
| Colors, radius, fonts | `assets/theme/src/assets/scss/theme/common/config.scss` (`$config` map) |
| Font files | `assets/theme/src/assets/fonts/lexend/` |
| Reference markup | `assets/theme/dist/main/*.html` |

Known values (verify, do not assume they are current): primary `#1E9579`,
secondary `#F5EEE9`, tertiary `#DDFF9A`, gray `#45454C`, border
`rgba(131,131,131,.25)`, radius `4px`, buttons `0`, body `Lexend`.

## Steps

1. **Re-read the source values** from `config.scss`. If a value changed there,
   the clone is wrong even if it looks fine.
2. **Diff the tokens** in `frontend/src/styles/globals.css` (`:root`,
   `.dark`, `@theme inline`) against the source. Every theme color must appear
   as an HSL triplet on a `--fu-*` name, with the source hex in the comment.
3. **Check the typeface**: `@font-face` names `Lexend`, weights 400/500/600/700,
   files present in `frontend/public/fonts/lexend/`, and no `@fontsource`
   import or Google Fonts `<link>` left in `layouts/Layout.astro`.
4. **Check geometry**: 4px radius on buttons/cards/badges; primary buttons flat
   (box-shadow none). The unlayered surface block at the end of `globals.css`
   is what beats `@layer components` — do not convert it to `!important`.
5. **Hunt hardcoded values** that escape the tokens:
   ```bash
   cd Clients/platform/frontend/src
   grep -rnE "#[0-9a-fA-F]{6}|border-radius: *[0-9]+px" components ui 2>/dev/null \
     | grep -v "var(--" | head -40
   ```
   Anything real is a token that should exist. Anything that must stay
   (source panel, syntax colors) needs a comment saying why.
6. **Gate**: `bun node_modules/astro/astro.js check` → 0 errors.

## Report format

| Check | Expected | Measured | Verdict |
|---|---|---|---|
| palette | teal/cream/lime | | |
| dark variants | lifted teal | | |
| fonts | Lexend 4 weights, self-hosted | | |
| radius | 4px / 0 buttons | | |
| hardcoded colors | none outside documented exceptions | | |

State plainly what was **not** viewed (no browser/screenshot) when the audit was
static-only.
