from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    # The account name is the business name as the owner wrote it.
    # Spaces and normal punctuation are allowed.
    username = models.CharField(
        _('name'),
        max_length=150,
        unique=True,
        help_text=_('Enter the name exactly as it is written. Spaces are allowed.'),
        error_messages={
            'unique': _('An account with this name already exists.'),
        },
    )

    ROLE_CUSTOMER = 'customer'
    ROLE_OWNER = 'owner'
    ROLE_CHOICES = [
        (ROLE_CUSTOMER, 'Customer'),
        (ROLE_OWNER, 'Business owner'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_CUSTOMER,
    )

    def __str__(self):
        return self.username
