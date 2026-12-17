"""Legacy alias — consolidated in ``apps.learning.views.enrollment``."""

from apps.learning.views.enrollment import (  # noqa: F401
    EnrollmentCreateAjaxView,
    enrollment_create_modal,
    enrollment_export_csv,
    enrollment_import_csv,
    enrollment_list,
    enrollment_status_update,
)

__all__ = [
    "EnrollmentCreateAjaxView",
    "enrollment_create_modal",
    "enrollment_export_csv",
    "enrollment_import_csv",
    "enrollment_list",
    "enrollment_status_update",
]
