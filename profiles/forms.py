from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):
    photo = forms.FileField(
        required=True,
        widget=forms.ClearableFileInput(attrs={"accept": "image/*"}),
        help_text="JPEG, PNG, WEBP or GIF up to 5 MB.",
    )

    class Meta:
        model = Profile
        fields = ["display_name", "photo"]
        widgets = {
            "display_name": forms.TextInput(attrs={"placeholder": "Ada Lovelace"}),
        }