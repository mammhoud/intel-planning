"""
API Schemas — Single source of truth for fusion-cms ↔ next-LMS API contracts (Pydantic).

Import pattern:
    from apps.core.schemas import (
        PaginatedResponse, SingleResponse, PaginationMeta,
        PublicationResponse, TeamMemberResponse,
        LoginRequest, RegisterRequest, AuthTokenResponse, UserResponse,
        ContactRequest, ContactResponse,
        HealthResponse, ErrorResponse,
    )
"""

from apps.core.schemas.core import (  # noqa: F401
    HealthResponse,
    ErrorResponse,
    PaginationMeta,
    PaginatedResponse,
    SingleResponse,
)

from apps.core.schemas.research import (  # noqa: F401
    PublicationResponse,
    TeamMemberResponse,
)

from apps.core.schemas.auth import (  # noqa: F401
    LoginRequest,
    RegisterRequest,
    UserResponse,
    AuthTokenResponse,
    AuthRefreshRequest,
    AuthRefreshResponse,
)

from apps.core.schemas.contact import (  # noqa: F401
    ContactRequest,
    ContactResponse,
)

from apps.core.schemas.site_settings import (  # noqa: F401
    SocialLinkResponse,
    FooterLinkItem,
    FooterLinkGroupResponse,
    SiteIdentityResponse,
    FooterDataResponse,
    SiteSettingsResponse,
)

from apps.core.schemas.blog import (  # noqa: F401
    BlogPostResponse,
    EventResponse,
    TestimonialResponse,
)

