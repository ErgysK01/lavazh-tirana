from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from .models import User


def owner_required(view):
    """Allow only logged-in business owners.

    Customers who open an owner page are sent back to the home page.
    """

    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.user.role != User.ROLE_OWNER:
            messages.error(request, 'Only business owners can open the dashboard.')
            return redirect('businesses:home')
        return view(request, *args, **kwargs)

    return wrapper
