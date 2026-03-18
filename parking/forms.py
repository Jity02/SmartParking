from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


# ===================================
# Register Form
# ===================================
class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'password1': forms.PasswordInput(attrs={'class': 'form-control'}),
            'password2': forms.PasswordInput(attrs={'class': 'form-control'}),
        }


# ===================================
# Email Form (Step 1 - Send OTP) - Gmail required
# ===================================
def validate_gmail(value):
    """Ensure email is a Gmail address for OTP delivery."""
    value = (value or "").strip().lower()
    if not value.endswith("@gmail.com") and not value.endswith("@googlemail.com"):
        raise forms.ValidationError(
            "OTP delivery requires a Gmail address. Please use your @gmail.com email."
        )


class EmailForm(forms.Form):
    email = forms.EmailField(
        validators=[validate_gmail],
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your Gmail address (e.g. you@gmail.com)'
        }),
        label="Gmail address",
        help_text="Enter your registered Gmail to receive the OTP. Other email providers are not supported."
    )


# ===================================
# OTP Form (Step 2 - Verify OTP)
# ===================================
class OTPForm(forms.Form):
    otp = forms.CharField(
        max_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter 6-digit OTP'
        })
    )


# ===================================
# New Password Form (Step 3)
# ===================================
class NewPasswordForm(forms.Form):
    new_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter new password'
        })
    )
