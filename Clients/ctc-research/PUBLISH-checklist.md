# Operit Custom Platform Research — Publishing Checklist & Screenshots Index

This page points at the live previews, screenshots, and pre-publish checklist for Operit Custom Platform Research.

## Guides

- [Publishing & Marketplace Guide](./PUBLISH.md)

## Live previews

- Homepage — `http://127.0.0.1:3002/` (dev) / production URL TBD
- Events — `http://127.0.0.1:3002/events/` (dev)
- Admin — `http://127.0.0.1:5070/admin/` (dev)
- API status — `http://127.0.0.1:5070/apis/auth/status/` (dev)

## Screenshots

See `frontend/docs/screenshots.md` inside the project for the captured page screenshots index. Before publishing, regenerate screenshots against the final build and confirm:

- homepage hero + nav
- events list
- event detail + registration/checkout
- profile registrations
- admin dashboard overview

## Pre-publish checklist

- [ ] Replace all `[Template Name]` / `[Purchase Now ...]` / `[View Live Preview ...]` placeholders in the guide.
- [ ] Verify all preview URLs above resolve and render.
- [ ] Refresh screenshots from the final build.
- [ ] Confirm frontend and backend are both in the package.
- [ ] Confirm docs cover install, file structure, customization, deployment.
- [ ] Choose marketplaces and prepare marketplace-specific copy.
- [ ] Set license, support window, and update policy.
