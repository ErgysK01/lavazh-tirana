from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """A Django user with a role: customer or business owner.

    Admins are normal Django superusers. They use the admin panel
    and do not need a third role.
    """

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
