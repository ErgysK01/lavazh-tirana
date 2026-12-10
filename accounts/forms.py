from django.contrib.auth.forms import UserCreationForm

from .models import User


class RegisterForm(UserCreationForm):
    """Registration form. The person chooses customer or owner."""

    class Meta:
        model = User
        fields = ('username', 'email', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['role'].label = 'I want to'
        self.fields['role'].choices = [
            (User.ROLE_CUSTOMER, 'Book car washes (customer)'),
            (User.ROLE_OWNER, 'Register my car wash (business owner)'),
        ]
        self.fields['email'].required = False
        self.order_fields(['username', 'email', 'role', 'password1', 'password2'])
