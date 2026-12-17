import inspect
import logging
import uuid

from wagtail import blocks
from wagtail.blocks.struct_block import BaseStructBlock

from .mixins import ResponsiveBlockMixin, StyledBlockMixin

logger = logging.getLogger(__name__)

__all__ = ["BaseBlock"]


def _install_struct_block_lookup_compat() -> None:
    """Let declarative ``StructBlock`` subclasses rebuild from a block lookup.

    Wagtail 8.0 makes ``child_blocks`` a required argument of
    ``BaseStructBlock.construct_from_lookup``. Blocks that declare their child
    fields on the class deconstruct without positional arguments, so cloning a
    StreamField (migration state rendering, ``field.clone()``) would raise
    ``TypeError: ... missing 1 required positional argument: 'child_blocks'``.
    Restore the optional-argument behaviour for those blocks.
    """
    method = getattr(BaseStructBlock, "construct_from_lookup", None)
    if method is None:
        return

    child_blocks = inspect.signature(method).parameters.get("child_blocks")
    if child_blocks is None or child_blocks.default is not inspect.Parameter.empty:
        return

    original = getattr(method, "__func__", method)

    @classmethod
    def construct_from_lookup(cls, lookup, child_blocks=None, **kwargs):
        return original(cls, lookup, child_blocks or [], **kwargs)

    BaseStructBlock.construct_from_lookup = construct_from_lookup


_install_struct_block_lookup_compat()


class BaseBlock(StyledBlockMixin, ResponsiveBlockMixin, blocks.StructBlock):
    """
    Enhanced base block class with built-in styling and responsive support.
    Provides common functionality for all blocks.
    """

    def get_block_classes(self, value):
        """Get CSS classes for the block container."""
        base_classes = self.get_styling_config().get("container", "")
        responsive_classes = self.get_responsive_classes(value)
        custom_classes = value.get("custom_css_class", "")

        classes = [base_classes, responsive_classes, custom_classes]
        return " ".join(filter(None, classes))

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)

        # Add framework info
        context["framework"] = self.style_framework
        context["css_prefix"] = self.css_prefix

        # Generate unique block ID
        block_id = f"block-{uuid.uuid4().hex[:8]}"
        context["block_id"] = block_id
        context["block_classes"] = self.get_block_classes(value)

        return context
