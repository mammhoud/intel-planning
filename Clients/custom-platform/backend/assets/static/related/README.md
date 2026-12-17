# Related Product Media

Screenshots and screencasts used by the Operit POS product pages on custom-platform.

## Naming convention

```text
related/<product-slug>/<edition>-<label>.<ext>
```

- `<edition>` comes first so related media stays easy to scan (`standard`, `pro`).
- Use descriptive kebab-case labels (`checkout`, `operations`, `screencast`).
- Use `jpg`/`png` for still captures and `gif` for animated screencasts.

## Operit POS media

| File | Description |
|------|-------------|
| `operit/standard-checkout.jpg` | Operit POS Standard checkout screen |
| `operit/standard-operations.jpg` | Operit POS Standard data and operations |
| `operit/standard-screencast.gif` | Full Operit POS Standard screencast |
| `operit/standard-walkthrough.gif` | Animated walkthrough of Standard POS |
| `operit/pro-admin-dashboard.jpg` | Operit POS Pro admin dashboard |
| `operit/pro-admin-products.jpg` | Operit POS Pro product administration |
| `operit/pro-admin-customers.jpg` | Operit POS Pro customer administration |
| `operit/pro-admin-sales.jpg` | Operit POS Pro sales administration |
| `operit/pro-admin-loyalty.jpg` | Operit POS Pro loyalty administration |
| `operit/pro-admin-settings.jpg` | Operit POS Pro settings administration |

The same files are mirrored in the Astro public tree at
`frontend/public/static/related/operit/` so Django and Astro resolve the
same `/static/related/operit/...` URLs.

## Animated media must stay browser-safe

Browsers fail to decode full-length screencasts stored as GIF (too many
frames / decoded pixels) and the gallery falls back to
"Preview unavailable. Open this capture.". Keep `gif` previews **≤ ~150
frames** (a ~12–15 s loop at ~10 fps), **≤ ~5 MB**, width **≤ 720 px**, and
re-encode with an adaptive palette + `disposal=2`. See
`../previews/README.md` for the full guideline (Aug 2026: the two Standard
GIFs were 229/458 frames at 10.4/54 MB and failed to decode; resampled to
115 frames at 5.2/7.3 MB).
