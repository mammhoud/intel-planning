"""Blog plugin — editorial articles with reviewer moderation.

Any signed-in user (student/author) can *submit* an article; the server
forces ``status="pending"`` and only a moderator can publish it — the
moderation contract promised by ``structa-landing.md`` (AI/editorial output
stays an unpublished draft until an authorized user approves it) applied to
user submissions.

Layout follows the plugin convention: ``apps.py`` (label pinned),
``site.py`` (django-fusion Application/Viewset), ``models.py``,
``views.py``, ``templates/blog/``.
"""
