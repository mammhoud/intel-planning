"""Wagtail StreamField blocks for learning courses."""

from wagtail import blocks


class AssignmentBlock(blocks.StructBlock):
    """Block for course assignments."""

    title = blocks.CharBlock(required=True)
    instructions = blocks.RichTextBlock(features=["bold", "italic", "link", "ol", "ul"])
    due_date = blocks.DateBlock(required=False)
    points = blocks.IntegerBlock(
        min_value=0, default=100, help_text="Total points for this assignment"
    )

    class Meta:
        icon = "edit"
        label = "Assignment"
        template = "courses/blocks/assignment_block.html"


class SimpleFormFieldBlock(blocks.StructBlock):
    """Simplified form field block with only essential configuration."""

    field_type = blocks.ChoiceBlock(
        choices=[
            ("text", "Text"),
            ("email", "Email"),
            ("tel", "Phone"),
            ("textarea", "Text Area"),
            ("select", "Dropdown"),
            ("checkbox", "Checkbox"),
            ("number", "Number"),
            ("date", "Date"),
        ],
        label="Field Type",
    )

    label = blocks.CharBlock(max_length=100, label="Field Label")
    name = blocks.CharBlock(max_length=50, label="Field Name")
    placeholder = blocks.CharBlock(max_length=100, required=False, label="Placeholder Text")
    help_text = blocks.CharBlock(max_length=200, required=False, label="Help Text")
    required = blocks.BooleanBlock(required=False, default=False, label="Required Field")

    choices = blocks.ListBlock(
        blocks.StructBlock(
            [
                ("value", blocks.CharBlock(max_length=100, label="Value")),
                ("label", blocks.CharBlock(max_length=100, label="Display Label")),
            ]
        ),
        required=False,
        label="Options",
        help_text="For dropdown fields only",
    )

    class Meta:
        icon = "th-list"
        label = "Form Field"


class MinimalContactFormBlock(blocks.StructBlock):
    """Simplified contact form block."""

    form_id = blocks.CharBlock(
        max_length=50,
        default="contact-form",
        label="Form ID",
        help_text="Unique ID for this form (used for DOM identification)",
    )

    fields = blocks.ListBlock(
        SimpleFormFieldBlock(),
        default=[
            {
                "field_type": "text",
                "label": "Full Name",
                "name": "name",
                "required": True,
                "placeholder": "Enter your full name",
            },
            {
                "field_type": "email",
                "label": "Email Address",
                "name": "email",
                "required": True,
                "placeholder": "Enter your email address",
            },
            {
                "field_type": "textarea",
                "label": "Message",
                "name": "message",
                "required": True,
                "placeholder": "How can we help you?",
            },
        ],
        label="Form Fields",
        help_text="Add, remove, or reorder form fields",
    )

    class Meta:
        icon = "paper-plane"
        label = "Contact Form"
        template = "blocks/minimal_contact_form.html"
