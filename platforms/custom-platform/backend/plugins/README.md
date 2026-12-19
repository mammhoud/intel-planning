# Plugins Tree

Product plugins live in `backend/plugins/` and are declared in `backend/core/catalogue.py`. Plugins are mounted by django-fusion `Application`/`Module` patterns and can also expose root URLs when explicitly mounted.

## Catalogue / mount map

| Plugin | App config | URL prefix (components) | Root mount | Notes |
|---|---|---|---|---|
| `learning` | `plugins.learning.apps.LearningConfig` | `/components/learning/...` (skipped in aggregate when ROOT_MOUNTED) | `/learning/` | Course catalog/enrollment/progress/teaching/quizzes |
| `ecomm` | `plugins.ecomm.apps.PluginsEcommConfig` | `/components/ecomm/...` | none | Cart/order/catalog |
| `blog` | `plugins.blog.apps.PluginsBlogConfig` | `/components/blog/...` | APIs/pages use it | Articles/submissions/moderation |
| `portfolio` | `plugins.portfolio.apps.PluginsPortfolioConfig` | `/components/portfolio/...` | none | Portfolio items |

`core.catalogue.ROOT_MOUNTED` contains `learning` to avoid duplicate `learning` namespace registration.

## Plugin controls

- Persistent toggle model: `core.PluginState` (`enabled`, `plugin_name`).
- Missing row = enabled.
- CLI:

```bash
python3 manage.py plugins_list
python3 manage.py plugins_enable blog --disable
python3 manage.py plugins_enable blog
```

- Admin/Wagtail: Plugin states are manageable in Django Unfold admin and Wagtail snippets.

## Separation rules

- Plugin business logic lives under `plugins/<name>/`.
- Cross-plugin imports should be minimal and explicit; prefer shared `core` services/utilities.
- Wagtail/Fusion/Unfold registrations belong in each plugin's `wagtail_hooks.py`/`admin.py`/`site.py`.
- Keep migrations inside the plugin that owns the model.
