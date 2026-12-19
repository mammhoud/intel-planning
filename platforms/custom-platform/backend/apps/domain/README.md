# apps.domain

## Purpose
Core business domain graph: people/users, organizations/corporates, workspaces, teams, memberships, and related services.

## Owns
- `models/` — `Person`, `Workspace`, `Team`, `TeamMembership`, org/company models.
- `handlers/models/manage_company.py` — Organization/Department/Country related models.
- `services/` — domain services.
- `admin.py` — Unfold admin registrations for operator controls.

## Does not own
- LMS course/enrollment logic (`plugins.learning`).
- Chat threads/messages (`apps.chat`).

## Installation
1. Add `"apps.domain"` to `INSTALLED_APPS`.
2. Run migrations:
   ```bash
   python3 manage.py migrate
   ```
3. (Optional) configure sites/company seed data per deployment.

## Separation notes
Other apps should reference domain models by FK/string and use services where available; do not duplicate person/workspace models.
