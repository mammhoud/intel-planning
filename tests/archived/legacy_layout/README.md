# Archived legacy-layout tests

These tests assert a repository layout that no longer exists after the
`projects/` flatten (`projects/lms/cms`, `projects/structa/backend`,
`projects/cms/portfolio`, `portfolio/`, `application/compose/`). They were
moved here instead of rewritten so the active suite stays meaningful; see
`conftest.py` for the collection guard.

- `test_cross_site_smoke.py`
- `test_website_settings.py`
- `test_event_page_template_isolation.py`
- `test_events_grid_pagination_lock.py`
- `test_lms_events_grid.py`

Restore and rewrite a file against the current `Clients/*` layout if the
coverage is still wanted.
