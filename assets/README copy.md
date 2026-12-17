# 📸 Documentation Assets

> Screenshots, product previews, and diagrams used across the Custom Platforms documentation.

## Directory Structure

```
docs/documentation/assets/
├── README.md                          # This file
├── screenshots/                        # Product screenshots
│   └── operit/                       # Operit POS screenshots
│       ├── admin-dashboard.jpg         # Unfold admin dashboard
│       ├── admin-products.jpg          # Product management
│       ├── admin-customers.jpg         # Customer list
│       ├── admin-sales.jpg             # Sales overview
│       ├── admin-loyalty.jpg           # Loyalty program
│       ├── admin-settings.jpg          # Admin settings
│       ├── frontend-home.jpg           # POS frontend home screen
│       └── frontend-data.jpg           # POS frontend data view
└── previews/                           # Product preview images
    └── operit/                       # Operit POS product previews
        ├── standard-front.jpg          # Standard POS front view
        ├── standard-back.jpg           # Standard POS back view
        ├── pro-admin-dashboard.jpg     # Pro admin dashboard
        ├── pro-admin-products.jpg      # Pro product management
        └── standard-walkthrough.gif    # Standard POS walkthrough screencast
```

## Naming Conventions

- **Screenshots:** `{product}-{section}-{description}.{ext}` — e.g., `operit-admin-dashboard.jpg`
- **Previews:** `{edition}-{view}.{ext}` — e.g., `standard-front.jpg`
- **Diagrams:** `{product}-{type}-{description}.{ext}` — e.g., `structa-architecture-overview.png`
- **Screencasts/GIFs:** `{product}-{description}.gif` — e.g., `standard-walkthrough.gif`

## Source Locations

| Asset Type | Source Directory | Notes |
|---|---|---|
| Operit POS admin screenshots | `POS/docs/screenshots/admin/` | Original captures |
| Operit POS frontend screenshots | `POS/docs/screenshots/frontend/` | Original captures |
| Operit POS product previews | `Clients/custom-platform/backend/assets/static/previews/operit/` | Used on landing site |
| Custom Platforms Landing related images | `Clients/custom-platform/backend/assets/static/related/operit/` | Product feature images |

## Adding New Assets

1. Place the file in the appropriate `docs/documentation/assets/{category}/{product}/` directory
2. Use a descriptive, kebab-case filename
3. Reference with a relative path from the docs root: `assets/screenshots/operit/admin-dashboard.jpg`
4. For large files (>1MB), consider compressing with `optipng` or `jpegoptim`
5. Update this README to include the new asset in the inventory

## Shared Load Assets

`assets/load-assets/` is the canonical shared location for loadable
content consumed across products (JSON dump fixtures for `load-dumps`, shared
seeds, content images). Product-specific loadable assets go under a
product-named subdirectory there. The path is exported by
`webpack/paths.js` as `loadAssetsDir`; see
`load-assets/README.md` for the layout and naming conventions.

## Shared Theme Library

`assets/theme/` is the shared, product-agnostic theme system with
tokenised design systems, BEM SCSS components, and HTML reference templates
organised by product domain (`default`, `lms`, `crm`, `pos`). Each theme uses
a `fu-<theme-name>-*` token prefix. See `theme/README.md` for the full
structure, token convention, and import instructions.

## Related

- [Shared Theme Library](theme/README.md)
- [Previews naming convention](https://github.com/mammhoud/workspace/blob/generic/docs/documentation/README.md)
- [Custom Platforms Landing preview assets](../Clients/custom-platform/backend/assets/static/previews/)
