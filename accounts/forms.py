from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text="Required. A 6-digit OTP will be sent to this email.")
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    role = forms.ChoiceField(choices=UserProfile.ROLE_CHOICES, initial='student', required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email address already exists.")
        return email

class UserProfileForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=50, 
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'})
    )
    last_name = forms.CharField(
        max_length=50, 
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'})
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'})
    )

    class Meta:
        model = UserProfile
        fields = [
            'phone_number', 'bio', 'avatar', 'dob', 'father_name', 'mother_name',
            'address', 'school_name', 'marks_10', 'marks_12',
            'college_name', 'domain_of_graduation', 'department',
            'specialization', 'current_class'
        ]
        widgets = {
            'phone_number': forms.TextInput(attrs={'placeholder': "Mobile Number e.g. +919876543210", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'bio': forms.Textarea(attrs={'placeholder': "Tell us about yourself...", 'rows': 3, 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'dob': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'style': 'padding: 0.8rem 1rem;'
            }),
            'father_name': forms.TextInput(attrs={'placeholder': "Father's Full Name", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'mother_name': forms.TextInput(attrs={'placeholder': "Mother's Full Name", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'address': forms.Textarea(attrs={'placeholder': "Your permanent address...", 'rows': 2, 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'school_name': forms.TextInput(attrs={'placeholder': "High School Name", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'marks_10': forms.NumberInput(attrs={'placeholder': "e.g. 85.5", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'marks_12': forms.NumberInput(attrs={'placeholder': "e.g. 91.2", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'college_name': forms.TextInput(attrs={'placeholder': "College/University Name", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'domain_of_graduation': forms.TextInput(attrs={'placeholder': "e.g. B.Tech / BCA", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'department': forms.TextInput(attrs={'placeholder': "e.g. CSE / IT", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'specialization': forms.TextInput(attrs={'placeholder': "e.g. Web Development / AI", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
            'current_class': forms.TextInput(attrs={'placeholder': "e.g. 3rd Year / 6th Sem / Class 12", 'class': 'form-control', 'style': 'padding: 0.8rem 1rem;'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email

class EmailLoginForm(forms.Form):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'name@example.com',
            'class': 'form-control',
            'autocomplete': 'email',
            'style': 'font-size: 1.1rem; padding: 0.85rem 1rem;'
        }),
        help_text="Enter your email address. We will send a 6-digit OTP code directly to your email."
    )

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if not email:
            raise forms.ValidationError("Please provide a valid email address.")
        return email


class OTPVerificationForm(forms.Form):
    otp_code = forms.CharField(
        max_length=6,
        min_length=6,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter 6-digit OTP',
            'class': 'form-control',
            'autocomplete': 'off',
            'style': 'font-size: 1.5rem; text-align: center; letter-spacing: 0.5rem; font-weight: 700;'
        }),
        help_text="Enter the 6-digit verification code sent to your email."
    )

    def clean_otp_code(self):
        code = self.cleaned_data.get('otp_code', '').strip()
        if not code.isdigit() or len(code) != 6:
            raise forms.ValidationError("OTP code must be exactly 6 digits.")
        return code


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Enter your registered email',
            'class': 'form-control',
            'style': 'font-size: 1.1rem; padding: 0.85rem 1rem;'
        })
    )

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if not User.objects.filter(email=email).exists():
            raise forms.ValidationError("No account is registered with this email address.")
        return email


class ResetPasswordForm(forms.Form):
    password = forms.CharField(
        label="New Password",
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter new password',
            'class': 'form-control',
            'style': 'font-size: 1.1rem; padding: 0.85rem 1rem;'
        }),
        min_length=6,
        required=True
    )
    password_confirm = forms.CharField(
        label="Confirm New Password",
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Confirm new password',
            'class': 'form-control',
            'style': 'font-size: 1.1rem; padding: 0.85rem 1rem;'
        }),
        required=True
    )

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', "Passwords do not match.")
        return cleaned_data
