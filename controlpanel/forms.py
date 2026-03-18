from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class AdminUserAddForm(UserCreationForm):
    """Form for admin to add new users."""
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2", "is_staff"]

        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "password1": forms.PasswordInput(attrs={"class": "form-control"}),
            "password2": forms.PasswordInput(attrs={"class": "form-control"}),
            "is_staff": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class AdminUserEditForm(forms.ModelForm):
    """Form for admin to edit user details."""
    new_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Leave blank to keep current",
        }),
        help_text="Leave blank to keep current password.",
    )

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name", "is_staff"]

        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "is_staff": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._instance = kwargs.get("instance")

    def clean_is_staff(self):
        """Prevent removing last admin."""
        is_staff = self.cleaned_data.get("is_staff")
        if self._instance and self._instance.is_staff and not is_staff:
            from django.contrib.auth.models import User
            staff_count = User.objects.filter(is_staff=True).count()
            if staff_count <= 1:
                raise forms.ValidationError(
                    "Cannot remove admin status from the last administrator."
                )
        return is_staff

    def save(self, commit=True):
        user = super().save(commit=False)
        new_password = self.cleaned_data.get("new_password")
        if new_password:
            user.set_password(new_password)
        if commit:
            user.save()
        return user
