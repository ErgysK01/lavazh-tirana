from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError

from .models import User


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        name = self.fields['username']
        name.label = 'Name'
        name.help_text = (
            'Business owners: type the car wash name exactly as you call it. '
            'Spaces are allowed, for example Lava Zh Blloku.'
        )
        name.widget.attrs['autocapitalize'] = 'words'
        self.fields['role'].label = 'I want to'
        self.fields['role'].choices = [
            (User.ROLE_CUSTOMER, 'Book car washes (customer)'),
            (User.ROLE_OWNER, 'Register my car wash (business owner)'),
        ]
        self.fields['email'].required = False
        self.order_fields(['username', 'email', 'role', 'password1', 'password2'])


class LoginForm(AuthenticationForm):
    role = forms.ChoiceField(
        label='Log in as',
        choices=[
            (User.ROLE_CUSTOMER, 'Customer'),
            (User.ROLE_OWNER, 'Business'),
        ],
    )

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields['username'].widget.attrs['autocapitalize'] = 'words'
        as_business = (
            request is not None
            and not self.is_bound
            and request.GET.get('as') == 'business'
        )
        if as_business:
            self.fields['role'].initial = User.ROLE_OWNER
        if self._logging_in_as_business():
            self.fields['username'].label = 'Car wash name'
            self.fields['username'].help_text = (
                'Type the car wash name exactly as you saved it.'
            )
        else:
            self.fields['username'].label = 'Name'
            self.fields['username'].help_text = 'The name you used when you registered.'
        self.order_fields(['role', 'username', 'password'])

    def _logging_in_as_business(self):
        if self.is_bound:
            return self.data.get('role') == User.ROLE_OWNER
        return self.fields['role'].initial == User.ROLE_OWNER

    def clean(self):
        role = self.cleaned_data.get('role')
        name = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')

        if name is not None and password:
            self.user_cache = self._authenticate(role, name, password)
            if self.user_cache is None:
                raise self.get_invalid_login_error()
            self.confirm_login_allowed(self.user_cache)

        return self.cleaned_data

    def _authenticate(self, role, name, password):
        if role == User.ROLE_OWNER:
            candidates = self._business_owners(name)
        else:
            candidates = list(
                User.objects.filter(username__iexact=name, role=User.ROLE_CUSTOMER)
            )

        for user in candidates:
            authenticated = authenticate(
                self.request,
                username=user.username,
                password=password,
            )
            if authenticated is not None:
                return authenticated
        return None

    def _business_owners(self, name):
        from businesses.models import Business

        owners = []
        seen = set()
        businesses = Business.objects.filter(name__iexact=name).select_related('owner')
        for business in businesses:
            owner = business.owner
            if owner.role == User.ROLE_OWNER and owner.pk not in seen:
                seen.add(owner.pk)
                owners.append(owner)
        for user in User.objects.filter(username__iexact=name, role=User.ROLE_OWNER):
            if user.pk not in seen:
                seen.add(user.pk)
                owners.append(user)
        return owners

    def get_invalid_login_error(self):
        if self.cleaned_data.get('role') == User.ROLE_OWNER:
            return ValidationError(
                'That car wash name and password do not match. '
                'Use the name you saved for the business.',
                code='invalid_login',
            )
        return super().get_invalid_login_error()
