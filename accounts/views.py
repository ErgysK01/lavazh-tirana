from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import RegisterForm
from .models import User


def _safe_next_url(request):
    """Return the 'next' address only if it stays on this site."""
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return None


def register_view(request):
    if request.user.is_authenticated:
        return redirect('businesses:home')

    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        if user.role == User.ROLE_OWNER:
            messages.success(request, 'Account created. Now add your car wash.')
            return redirect('businesses:dashboard')
        messages.success(request, 'Account created. You can now book a car wash.')
        return redirect('businesses:home')

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('businesses:home')

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, 'You are now logged in.')
        next_url = _safe_next_url(request)
        if next_url:
            return redirect(next_url)
        if user.role == User.ROLE_OWNER:
            return redirect('businesses:dashboard')
        return redirect('businesses:home')

    return render(request, 'accounts/login.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('businesses:home')
