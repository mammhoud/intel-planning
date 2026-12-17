from django import forms
from .models import Comment, Application


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content", "author_name", "author_email"]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 4, "placeholder": "Write your comment...", "class": "comment-input"}),
            "author_name": forms.TextInput(attrs={"placeholder": "Your name", "class": "form-input"}),
            "author_email": forms.EmailInput(attrs={"placeholder": "Your email", "class": "form-input"}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user and user.is_authenticated:
            self.fields["author_name"].initial = user.username
            self.fields["author_email"].initial = user.email
            self.fields["author_name"].widget.attrs["readonly"] = True
            self.fields["author_email"].widget.attrs["readonly"] = True


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = [
            "role", "category", "title", "summary", "description",
            "experience_years", "publications_count", "affiliations",
            "contact_email", "portfolio_url",
        ]
        widgets = {
            "role": forms.Select(attrs={"class": "form-select"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "summary": forms.Textarea(attrs={"rows": 3, "class": "form-input"}),
            "description": forms.Textarea(attrs={"rows": 6, "class": "form-input"}),
            "affiliations": forms.TextInput(attrs={"class": "form-input"}),
            "contact_email": forms.EmailInput(attrs={"class": "form-input"}),
            "portfolio_url": forms.URLInput(attrs={"class": "form-input"}),
        }
