"""One-off: replace the legacy \"CTC\" brand in Wagtail page content.

Walks every page's concrete fields (str, dict, list), rewrites the brand name,
and republishes the pages that changed. Run once per project's dev database:

    DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py shell < scripts/rebrand_pages.py

Idempotent: a second run reports zero changes.
"""

import json

from django.apps import apps

NEW = "Operit Custom Platform Research"
# Both legacy spellings appear in the imported CTC dataset: the full company
# name in body copy and the short "CTC Hub" product name in block titles.
OLD_NAMES = ("Operit Custom Platform Research", "CTC Hub")

Page = apps.get_model("wagtailcore", "Page")


def rewrite(value):
    """Return (new_value, changed) with any legacy brand replaced."""
    # StreamField values are StreamValue objects, not plain lists; rewrite the
    # underlying raw_data so nested block copy is covered too. raw_data is a
    # RawDataView, so normalise it to plain JSON first and hand the rewritten
    # list back — assigning a list to a StreamField is supported.
    if hasattr(value, "raw_data"):
        raw = value.raw_data
        if not isinstance(raw, (list, dict)):
            # RawDataView is a MutableSequence over the block list.
            raw = list(raw)
        return rewrite(raw)
    # JSON-encoded text columns (e.g. TableBlock payloads) arrive as strings.
    if isinstance(value, str) and value.lstrip().startswith(("[", "{")) and any(
        old in value for old in OLD_NAMES
    ):
        try:
            parsed, changed = rewrite(json.loads(value))
        except Exception:
            parsed, changed = None, False
        if changed:
            return json.dumps(parsed), True
    if isinstance(value, str):
        text = value
        for old in OLD_NAMES:
            text = text.replace(old, NEW)
        return (text, True) if text != value else (value, False)
    if isinstance(value, dict):
        changed = False
        out = {}
        for key, item in value.items():
            new_item, item_changed = rewrite(item)
            out[key] = new_item
            changed = changed or item_changed
        return (out, changed) if changed else (value, False)
    if isinstance(value, list):
        changed = False
        out = []
        for item in value:
            new_item, item_changed = rewrite(item)
            out.append(new_item)
            changed = changed or item_changed
        return (out, changed) if changed else (value, False)
    return value, False


def main():
    total_pages = 0
    total_fields = 0
    for page in Page.objects.all():
        specific = page.specific
        updated = []
        for field in specific._meta.get_fields():
            if not hasattr(field, "attname"):
                continue
            try:
                value = getattr(specific, field.attname)
            except Exception:
                continue
            new_value, changed = rewrite(value)
            if changed:
                setattr(specific, field.attname, new_value)
                updated.append(field.name)
        if updated:
            specific.save_revision().publish()
            total_pages += 1
            total_fields += len(updated)
            print(f"  {specific.slug}: {', '.join(updated)}")
    print(f"pages updated: {total_pages} | fields: {total_fields}")


main()
