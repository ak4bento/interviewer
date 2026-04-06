from django import forms
from .models import Knowledge


class KnowledgeForm(forms.ModelForm):
    class Meta:
        model = Knowledge
        fields = ["title", "content", "file"]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "Enter knowledge title",
                }
            ),
            "content": forms.Textarea(
                attrs={
                    "class": "form-textarea",
                    "rows": 10,
                    "placeholder": "Enter knowledge content here...",
                }
            ),
            "file": forms.FileInput(
                attrs={
                    "class": "form-file",
                }
            ),
        }
