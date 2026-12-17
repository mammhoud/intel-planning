"""Content page models — reconstructed from migrations.

The original per-module source is missing from this checkout; the six page
models are reconstructed verbatim from ``apps/content/migrations`` so the
Wagtail admin registration, dump-data loading, and render tests keep working.
"""

from .about import AboutPage
from .contact import ContactPage
from .events import EventPage
from .home import HomePage
from .marketing import MarketingPage
from .services import ServicesPage
from .team import TeamPage

__all__ = [
    "AboutPage",
    "ContactPage",
    "EventPage",
    "HomePage",
    "MarketingPage",
    "ServicesPage",
    "TeamPage",
]
