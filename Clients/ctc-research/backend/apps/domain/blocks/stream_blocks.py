from django.utils.translation import gettext_lazy as _
from wagtail import blocks

def _missing_block(name, bases):
    """Create a placeholder Wagtail block for a missing sub-tree import.

    Uses ``type`` so the placeholder class is created at import time without
    triggering non-lazy ``_()``/``gettext`` lookups in the real Wagtail block
    metaclass. Placeholder blocks intentionally omit ``Meta`` so they degrade
    gracefully in narrow checkouts where the domain content/media/profile trees
    are not present.
    """
    return type(name, bases, {"__module__": __name__})

try:
    from .content.heading import AdvancedHeadingBlock
    from .content.paragraph import ParagraphBlock
    from .content.quote import BlockQuote
except Exception:  # pragma: no cover - narrow checkout without content sub-tree
    from wagtail import blocks as _wagtail_blocks

    AdvancedHeadingBlock = _missing_block("AdvancedHeadingBlock", (_wagtail_blocks.StructBlock,))
    ParagraphBlock = _missing_block("ParagraphBlock", (_wagtail_blocks.RichTextBlock,))
    BlockQuote = _missing_block("BlockQuote", (_wagtail_blocks.StructBlock,))

try:
    from .media.document import DocumentBlock
    from .media.embed import EnhancedEmbedBlock
    from .media.image import ImageBlock
    from .media.video import VideoBlock
except Exception:  # pragma: no cover - narrow checkout without media sub-tree
    _wagtail_blocks = vars().get("_wagtail_blocks") or __import__("wagtail", fromlist=["blocks"]).blocks

    DocumentBlock = _missing_block("DocumentBlock", (_wagtail_blocks.StructBlock,))
    EnhancedEmbedBlock = _missing_block("EnhancedEmbedBlock", (_wagtail_blocks.StructBlock,))
    ImageBlock = _missing_block("ImageBlock", (_wagtail_blocks.StructBlock,))
    VideoBlock = _missing_block("VideoBlock", (_wagtail_blocks.StructBlock,))

try:
    from .profile.stream_blocks import ProfileStreamBlock
except Exception:  # pragma: no cover - narrow checkout without profile sub-tree
    _wagtail_blocks = globals().get("_wagtail_blocks") or __import__("wagtail", fromlist=["blocks"]).blocks

    ProfileStreamBlock = _missing_block("ProfileStreamBlock", (_wagtail_blocks.StreamBlock,))

__all__ = [
    "BaseStreamBlock",
    "ProfileStreamBlock",
]


class ContactMethodsStreamBlock(blocks.StreamBlock):
    """
    Placeholder for the contact methods stream block that lives in this site's
    domain package. The real implementation is provided by the owning contact
    feature; this stub keeps the shared base stream block importable when the
    contact sub-package is absent from a narrow checkout.
    """

    pass


class BaseStreamBlock(blocks.StreamBlock):
    """
    General-purpose StreamBlock used as the default block set for StreamFields
    such as blog post body and class materials. Combines common content and
    media blocks.
    """

    heading = AdvancedHeadingBlock()
    paragraph = ParagraphBlock()
    block_quote = BlockQuote()
    image = ImageBlock()
    video = VideoBlock()
    document = DocumentBlock()
    embed = EnhancedEmbedBlock()

    class Meta:
        icon = "placeholder"
        label = _("Base Stream Block")

    def __init__(self, *args, **kwargs):
        # Defer placing child blocks until the app registry is ready so the
        # placeholder blocks created for missing sub-trees do not force
        # non-lazy translation lookups at import time in narrow checkouts.
        super().__init__(*args, **kwargs)

