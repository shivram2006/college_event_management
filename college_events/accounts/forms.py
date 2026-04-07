from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.conf import settings
from .models import User, OrganizerRequest

EMPTY_BRANCH = [('', '— Select Branch —')]
EMPTY_YEAR   = [('', '— Select Year —')]
EMPTY_GROUP  = [('', '— Select Group —')]

# ── Public registration: STUDENT or ORGANIZER only ──────────────────────────
PUBLIC_ROLE_CHOICES = [
    ('student',   'Student'),
    ('organizer', 'Organizer / Club'),
]


class RegisterForm(forms.ModelForm):
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Min 8 characters'}),
        min_length=8,
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Re-enter password'}),
    )
    role = forms.ChoiceField(
        choices=PUBLIC_ROLE_CHOICES,
        initial='student',
        label='I am a',
    )
    branch = forms.ChoiceField(choices=EMPTY_BRANCH + User.BRANCH_CHOICES, required=False)
    year   = forms.ChoiceField(choices=EMPTY_YEAR   + User.YEAR_CHOICES,   required=False)
    student_group = forms.ChoiceField(
        choices=EMPTY_GROUP + User.GROUP_CHOICES, required=False,
        label='Student Group / Section'
    )

    # Organizer-only fields
    club_name = forms.CharField(
        required=False, max_length=200,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Tech Club, Cultural Committee'}),
        label='Club / Department Name',
    )
    organizer_reason = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Why do you need organizer access? What events will you post?'}),
        label='Purpose / Reason',
    )

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'role', 'branch', 'year', 'student_group', 'phone']
        widgets = {
            'username':   forms.TextInput(attrs={'placeholder': 'Letters, numbers, @/./+/-/_ only'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'First name'}),
            'last_name':  forms.TextInput(attrs={'placeholder': 'Last name'}),
            'email':      forms.EmailInput(attrs={'placeholder': 'your@email.com'}),
            'phone':      forms.TextInput(attrs={'placeholder': '10-digit mobile number'}),
        }

    # ── field-level validation ──────────────────────────────────────────────
    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if not username:
            raise ValidationError('Username is required.')
        if ' ' in username:
            raise ValidationError('Username cannot contain spaces. Use _ or - instead.')
        try:
            UnicodeUsernameValidator()(username)
        except ValidationError:
            raise ValidationError('Only letters, numbers and @/./+/-/_ characters allowed.')
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError(f'"{username}" is already taken. Please choose another.')
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if email and User.objects.filter(email__iexact=email).exists():
            raise ValidationError('An account with this email already exists.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            digits = phone.replace(' ', '').replace('-', '')
            if not digits.isdigit() or len(digits) < 10:
                raise ValidationError('Enter a valid 10-digit phone number.')
            return digits
        return phone

    def clean_role(self):
        role = self.cleaned_data.get('role')
        # HARD BLOCK: admin role is never allowed via public form
        if role == 'admin':
            raise ValidationError(
                'Admin accounts cannot be created via public registration. '
                'Contact your system administrator.'
            )
        return role

    def clean(self):
        cleaned = super().clean()
        role   = cleaned.get('role')
        branch = cleaned.get('branch')
        year   = cleaned.get('year')

        # Student validations
        if role == 'student':
            if not branch:
                self.add_error('branch', 'Branch is required for student accounts.')
            if not year:
                self.add_error('year', 'Year is required for student accounts.')

        # Organizer validations
        if role == 'organizer':
            if not cleaned.get('club_name', '').strip():
                self.add_error('club_name', 'Please enter your club or department name.')
            if not cleaned.get('organizer_reason', '').strip():
                self.add_error('organizer_reason', 'Please briefly explain why you need organizer access.')

        # Password match
        pw  = cleaned.get('password')
        cpw = cleaned.get('confirm_password')
        if pw and cpw and pw != cpw:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])

        if user.role == 'organizer':
            # Organizer starts as STUDENT until admin approves
            user.role = 'student'
            user._pending_organizer = True
            user._club_name         = self.cleaned_data.get('club_name', '')
            user._org_reason        = self.cleaned_data.get('organizer_reason', '')
        else:
            user._pending_organizer = False
            # Clear organizer-irrelevant fields for students
            user.student_group = self.cleaned_data.get('student_group', '')

        if commit:
            user.save()
            if user._pending_organizer:
                OrganizerRequest.objects.create(
                    user=user,
                    club_name=user._club_name,
                    reason=user._org_reason,
                )
        return user


class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Username or email', 'autofocus': True})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Your password'})
    )

    def clean_username(self):
        return self.cleaned_data.get('username', '').strip()


class ProfileUpdateForm(forms.ModelForm):
    branch = forms.ChoiceField(choices=EMPTY_BRANCH + User.BRANCH_CHOICES, required=False)
    year   = forms.ChoiceField(choices=EMPTY_YEAR   + User.YEAR_CHOICES,   required=False)
    student_group = forms.ChoiceField(
        choices=EMPTY_GROUP + User.GROUP_CHOICES, required=False,
        label='Student Group / Section'
    )

    class Meta:
        model  = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'branch', 'year', 'student_group', 'bio', 'profile_pic', 'email_notifications']
        widgets = {
            'phone': forms.TextInput(attrs={'placeholder': '10-digit mobile number'}),
            'bio':   forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell us about yourself...'}),
        }
