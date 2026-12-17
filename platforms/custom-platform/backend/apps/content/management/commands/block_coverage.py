"""Verify that every StreamField block a page can publish is actually renderable.

Two invariants, both cheap to check here and expensive to discover in production:

1. **Renderable blocks.** A block that sits directly in a page model's
   ``StreamField`` (or inside a ``StreamBlock`` field) is handed to Wagtail's
   ``{% include_block %}``, which needs a template — from ``Meta.template`` or
   by convention. A product block with neither raises ``TemplateDoesNotExist``
   the moment an editor publishes one, so this command renders nothing: it
   checks that the declared template exists and is loadable.
2. **API coverage.** ``_page_to_dict`` serialises ``SECTION_STACK_FIELDS``
   through ``SECTION_ITEM_LIST_KEYS``. A key in that mapping that names no real
   block type is a stale contract entry: the section still serialises, but its
   items are no longer flattened the way the Astro road expects.

The Astro road is not introspected: it composes pages by hand from the
flattened lists and the ``sections`` headings. Keeping the *data* contract
honest is the part that can be verified without a browser, and it is what both
roads consume.

Usage:
    python manage.py block_coverage [--json]
"""

from __future__ import annotations

import json

from django.core.management.base import BaseCommand, CommandError
from django.template import TemplateDoesNotExist
from django.template.loader import get_template
from wagtail.blocks import ListBlock, StreamBlock
from wagtail.fields import StreamField
from wagtail.models import get_page_models

PRODUCT_BLOCK_MODULE = "apps.content"


def _product_block(block) -> bool:
    """True for the project's own blocks — Wagtail builtins never need a check."""
    return block.__class__.__module__.startswith(PRODUCT_BLOCK_MODULE)


def _renderable_blocks(stream_block) -> list[tuple[str, object]]:
    """Top-level blocks of a StreamField that must resolve their own template.

    ``StreamBlock`` entries are containers rendered by their children, so they
    are walked through rather than checked. ``ListBlock`` items are rendered by
    the list's template, so only the list itself is checked.
    """
    found: list[tuple[str, object]] = []
    stack = list(stream_block.child_blocks.items())
    while stack:
        name, block = stack.pop()
        if isinstance(block, StreamBlock):
            stack.extend(block.child_blocks.items())
            continue
        if _product_block(block):
            found.append((name, block))
    return found


def _template_problem(block) -> str | None:
    """Return a reason the block cannot render, or None when its template loads."""
    template = getattr(getattr(block, "meta", None), "template", None)
    if not template:
        return f"{block.__class__.__name__} declares no Meta.template"
    try:
        get_template(template)
    except TemplateDoesNotExist:
        return f"{block.__class__.__name__} → template {template!r} not found"
    except Exception as exc:  # noqa: BLE001 - a broken template is a finding, not a crash
        return f"{block.__class__.__name__} → template {template!r} failed: {exc}"
    return None


class Command(BaseCommand):
    help = "Verify every page StreamField block renders and the section API contract is current."

    def add_arguments(self, parser):
        parser.add_argument(
            "--json",
            action="store_true",
            help="Print the report as JSON instead of human-readable text.",
        )

    def handle(self, *args, **options):
        from apps.content.blocks import SECTION_STACK_FIELDS
        from apps.pages.api import SECTION_ITEM_LIST_KEYS

        template_failures: list[dict[str, str]] = []
        section_block_types: dict[str, set[str]] = {}
        checked = 0

        for model in get_page_models():
            for field in model._meta.get_fields():
                if not isinstance(field, StreamField):
                    continue
                stream_block = field.stream_block
                names = set(stream_block.child_blocks)
                if field.name in SECTION_STACK_FIELDS:
                    for name in names:
                        section_block_types.setdefault(name, set()).add(
                            f"{model.__name__}.{field.name}"
                        )
                for _name, block in _renderable_blocks(stream_block):
                    checked += 1
                    problem = _template_problem(block)
                    if problem:
                        template_failures.append(
                            {
                                "page": model.__name__,
                                "field": field.name,
                                "block": block.__class__.__name__,
                                "detail": problem,
                            }
                        )

        stale_mappings = sorted(set(SECTION_ITEM_LIST_KEYS) - set(section_block_types))

        report = {
            "blocks_checked": checked,
            "template_failures": template_failures,
            "section_block_types": {k: sorted(v) for k, v in sorted(section_block_types.items())},
            "unmapped_sections": sorted(set(section_block_types) - set(SECTION_ITEM_LIST_KEYS)),
            "stale_section_mappings": stale_mappings,
        }

        if options["json"]:
            self.stdout.write(json.dumps(report, indent=2))
        else:
            self.stdout.write(
                f"Checked {checked} block declarations across {len(section_block_types)} "
                f"section types."
            )
            if template_failures:
                self.stdout.write("Blocks that cannot render:")
                for row in template_failures:
                    self.stdout.write(
                        f"  {row['page']}.{row['field']} → {row['detail']}"
                    )
            if stale_mappings:
                self.stdout.write(
                    "SECTION_ITEM_LIST_KEYS entries naming no section block type: "
                    + ", ".join(stale_mappings)
                )

        if template_failures or stale_mappings:
            raise CommandError(
                f"{len(template_failures)} unrenderable block declaration(s), "
                f"{len(stale_mappings)} stale section mapping(s)."
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"✅ Block coverage OK ({checked} declarations, "
                f"{len(section_block_types)} section types, all templates load)."
            )
        )
