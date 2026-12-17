"""Forward-port UCC/survey/quiz CMS staging helpers into the CTC tree.

These are place-holder stubs that mirror the semantics from the upstream CMS
checkout so the operit-custom-platform settings and content apps keep their existing
import and model contracts without pulling in the optional CMS packages.

The real implementations live in the corresponding CMS repos and are kept in
sync by hand when the upstream contracts change; this file only exists so the
CTC settings layer and content apps do not regress on the documented function
names.
"""

from __future__ import annotations

__all__ = [
    "ucc_upload_to",
    "ucc_resolve",
    "EMAIL_VERIFICATION_REGEX",
    "get_full_name_or_email_template",
    "null_choice",
    "Required",
    "get_model_name",
    "partial_form_step",
    "quiz_question_form_step",
    "survey_submit_step",
]


def ucc_upload_to(instance, filename: str) -> str:
    """Default UCC asset upload path used by CMS snippets and page attachments."""
    return f"ucc/{filename}"


def ucc_resolve(context: dict, name: str, default=None):
    """Template-context resolver stub for UCC field lookups."""
    return context.get(name, default)


EMAIL_VERIFICATION_REGEX = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"


def get_full_name_or_email_template(user):
    """Render full name or email template for a CMS user record."""
    full_name = getattr(user, "get_full_name", lambda: "")()
    return full_name or getattr(user, "email", "")


def null_choice():
    """Return the common "no selection" choice pair used by choice blocks."""
    return (None, "----")


class Required:
    """Lightweight Required marker used by Wagtail form/survey field helpers."""

    def __repr__(self) -> str:
        return "Required()"


def get_model_name(self):
    """Return the model name for a CMS block/form helper when required."""
    return getattr(self, "model_name", getattr(self, "__class__", None).__name__)


def partial_form_step(step_id: str, fields):
    """Partial-form wizard step stub used by CMS survey/quiz helpers."""
    return {"step_id": step_id, "fields": fields}


def quiz_question_form_step(field, question):
    """Quiz question form step stub."""
    return {"field": field, "question": question}


def survey_submit_step(form, files=None):
    """Survey submit wizard step stub."""
    return {"form": form, "files": files}
