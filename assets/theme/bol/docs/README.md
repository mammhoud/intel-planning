# UBold Documentation Site

This is the UBold admin template documentation site, moved from the legacy
`bol/Docs/` location to `bol/docs/` as part of the theme reorganization.

## Structure

```text
bol/docs/
├── index.html              # Documentation home / introduction
├── getting-started.html    # Installation and setup guide
├── folder-structure.html   # Directory layout explanation
├── layouts.html            # Layout options (horizontal, boxed, compact…)
├── sidebar.html            # Sidebar variations
├── topbar.html             # Topbar variations
├── theme-skin-setup.html   # Theme skin configuration
├── dark-mode.html          # Dark mode setup
├── sources.html            # Third-party library credits
├── changelog.html          # Version history
└── assets/
    ├── css/                # Built CSS (app.min.css, vendor.min.css)
    ├── js/                 # Built JS (config.js, app.js)
    ├── images/             # Logos, favicon, product images
    └── fonts/              # Webfont files
```

## Usage

Open `index.html` in a browser to browse the documentation. The site uses
Flatpickr calendar CSS, Bootstrap 5, and Tabler icons loaded from CDN.

## Integration

The `head-css.html` partial references:
- `assets/js/config.js` — runtime theme/skin config
- `assets/css/vendor.min.css` — vendor CSS bundle
- `assets/css/app.min.css` — UBold app CSS bundle

These are the same asset paths used by the UBold `src/` HTML pages.
