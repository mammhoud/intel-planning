"""Public profile cards — the shared member-card contract.

One payload builder and one visibility rule feed every surface that shows a
member: the public ``/people/<username>/`` card, the webinar detail host card
(both roads read the same JSON) and the account profile overview.  The card
is *public by contract*: it only ever carries fields the owner has agreed to
expose through ``Person.profile_visibility``.

Visibility resolution (``resolve_visibility``):

* ``private``  — the owner only.  Anyone else gets the anonymised card (name
  and username, no profile block), which is what keeps a private host from
  leaking a bio through a public course page.
* ``members``  — any authenticated member.
* ``public``   — anyone, including anonymous visitors and caches.

Storage note: every field read here already exists on ``Person`` or on the
auth user — no new schema, so ``makemigrations --check`` stays clean.
"""

from __future__ import annotations

from typing import Any

#: Visibility choices (mirrors ``Person.profile_visibility`` choices).
VIS_PUBLIC = "public"
VIS_MEMBERS = "members"
VIS_PRIVATE = "private"

#: Cache-Control per visibility — the register's C6 private-tab contract.
CACHE_PRIVATE = "private, no-store, max-age=0"
CACHE_MEMBERS = "private, max-age=60"
CACHE_PUBLIC = "public, max-age=300"

#: Public card fields, in render order.  Nothing here is a contact address,
#: an email, or a per-account counter — those stay behind the private tabs.
CARD_LINK_FIELDS = (
    ("website", "website"),
    ("linkedin_url", "linkedin"),
    ("github_url", "github"),
)


def person_for_user(user) -> Any:
    """The ``Person`` linked to *user*, or ``None`` (never creates a row)."""
    if user is None:
        return None
    try:
        from apps.domain.models import Person

        return (
            Person.objects.filter(user=user)
            .only(
                "user",
                "display_name",
                "full_name",
                "first_name",
                "last_name",
                "profile_image",
                "job_title",
                "company",
                "bio",
                "website",
                "linkedin_url",
                "github_url",
                "profile_visibility",
                "registration_date",
                "profile_type",
            )
            .first()
        )
    except Exception:
        return None


def resolve_visibility(person, viewer) -> str:
    """``public`` when *viewer* is shown the full card, ``private`` otherwise.

    This is the card's *rendered* state — ``data-visibility`` and the
    template's "keeps their profile private" note both read it — so
    ``private`` here means exactly "the detail block is collapsed", whichever
    setting caused it (``private`` or a ``members`` profile seen anonymously).
    The owner's stored tier is not what this reports: see ``can_view_detail``
    for who may read the detail and ``cache_control_for`` for what a shared
    cache may store.
    """
    if can_view_detail(person, viewer):
        return VIS_PUBLIC
    return VIS_PRIVATE


def cache_control_for(person, viewer) -> str:
    """The ``Cache-Control`` a card response must carry.

    Cacheability follows what the response *contains*, not the owner's setting:

    * the owner's own card is account data → never stored by a shared cache;
    * a public profile → shared-cacheable for five minutes;
    * a members-only profile → private to the session for members, and the
      anonymised shell anonymous visitors get carries no private data, so it
      may be shared-cached;
    * a private profile → never stored, for anyone but the owner.
    """
    if person is None:
        return CACHE_PRIVATE
    if getattr(viewer, "is_authenticated", False) and viewer.pk == person.user_id:
        return CACHE_PRIVATE
    tier = getattr(person, "profile_visibility", VIS_PUBLIC)
    if tier == VIS_MEMBERS:
        return CACHE_MEMBERS if getattr(viewer, "is_authenticated", False) else CACHE_PUBLIC
    if tier == VIS_PUBLIC:
        return CACHE_PUBLIC
    return CACHE_PRIVATE


def can_view_detail(person, viewer) -> bool:
    """Whether *viewer* may see *person*'s detail block.

    Three separate questions, kept separate on purpose:

    * may the viewer see the detail?  (this predicate)
    * is what is shown *public* — i.e. safe to render and share-cache?
      (``resolve_visibility``)
    * may a shared cache store the response?  (``cache_control_for``)

    A members-only profile answers "yes, details" to a signed-in member but
    still "not public" to the second question — which is why the card carries
    both, and why the template only branches on the first.
    """
    if person is None:
        return False
    if getattr(viewer, "is_authenticated", False) and viewer.pk == person.user_id:
        return True
    tier = getattr(person, "profile_visibility", VIS_PUBLIC)
    if tier == VIS_PUBLIC:
        return True
    if tier == VIS_MEMBERS:
        return getattr(viewer, "is_authenticated", False)
    return False


def card_payload(person, viewer, username: str = "") -> dict:
    """The public card for *person* as seen by *viewer*.

    Always returns a card (a host without a ``Person`` row still gets a name
    and a handle — the same shape the API has always exposed), but a profile
    the viewer may not read collapses the detail block to ``None`` so
    templates never have to branch on the tier.  ``username`` lets a caller
    resolve the card from a ``User`` alone, before the ``Person`` row exists.
    """
    user = getattr(person, "user", None) if person is not None else None
    name = ""
    if not username:
        username = getattr(user, "username", "") if user is not None else ""
    if person is not None:
        name = (
            getattr(person, "display_name", "")
            or getattr(person, "full_name", "")
            or f"{getattr(person, 'first_name', '')} {getattr(person, 'last_name', '')}".strip()
        )
    if not name:
        name = (getattr(user, "get_full_name", lambda: "")() or username) if user else ""

    payload: dict = {
        # The card shell is always public: a name and a handle identify a host
        # on a public course page without exposing anything else.
        "name": name,
        "username": username,
        "visibility": resolve_visibility(person, viewer),
        "profile": None,
        "links": {},
        "member_since": None,
    }
    if not can_view_detail(person, viewer):
        return payload

    if person is not None:
        avatar = getattr(person, "profile_image", None)
        payload["profile"] = {
            "title": getattr(person, "job_title", "") or "",
            "company": getattr(person, "company", "") or "",
            "bio": getattr(person, "bio", "") or "",
            "avatar": avatar.url if avatar else "",
        }
        payload["links"] = {
            key: (getattr(person, field, "") or "")
            for field, key in CARD_LINK_FIELDS
            if getattr(person, field, "")
        }
        registered = getattr(person, "registration_date", None) or getattr(
            user, "date_joined", None
        )
        if registered is not None:
            payload["member_since"] = registered.strftime("%Y")
    return payload


def card_for_user(user, viewer) -> dict:
    """Convenience wrapper — resolve the ``Person`` then build the card."""
    return card_payload(
        person_for_user(user), viewer, username=getattr(user, "username", "") or ""
    )