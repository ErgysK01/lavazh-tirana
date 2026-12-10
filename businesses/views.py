from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import owner_required
from accounts.models import User
from bookings.forms import BookingForm
from bookings.models import Booking

from .forms import BusinessForm, ServiceForm
from .models import NEIGHBORHOODS, Business, Service


def _owner_business(user):
    """Return this owner's car wash, or None if they have not created it yet."""
    try:
        return user.business
    except Business.DoesNotExist:
        return None


def home(request):
    """List car washes. Search by name and filter by neighborhood."""
    query = request.GET.get('q', '').strip()
    neighborhood = request.GET.get('neighborhood', '').strip()
    valid_neighborhoods = {code for code, _label in NEIGHBORHOODS}
    if neighborhood not in valid_neighborhoods:
        neighborhood = ''

    businesses = Business.objects.all()
    if query:
        businesses = businesses.filter(name__icontains=query)
    if neighborhood:
        businesses = businesses.filter(neighborhood=neighborhood)

    return render(request, 'businesses/home.html', {
        'businesses': businesses,
        'query': query,
        'selected_neighborhood': neighborhood,
        'neighborhoods': NEIGHBORHOODS,
    })


def detail(request, pk):
    """Car wash page, including the booking form for logged-in customers."""
    business = get_object_or_404(Business, pk=pk)
    services = business.services.all()
    form = BookingForm(business=business)

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to book a car wash.')
            return redirect('accounts:login')
        if request.user.role != User.ROLE_CUSTOMER:
            messages.error(request, 'Only customers can make a booking.')
            return redirect('businesses:detail', pk=business.pk)

        form = BookingForm(request.POST, business=business)
        if form.is_valid():
            Booking.objects.create(
                customer=request.user,
                business=business,
                service=form.cleaned_data['service'],
                date=form.cleaned_data['date'],
                time=form.cleaned_data['time'],
                plate_number=form.cleaned_data['plate_number'],
            )
            messages.success(
                request,
                'Your booking was saved. It stays Pending until the business confirms it.',
            )
            return redirect('bookings:my_bookings')

    return render(request, 'businesses/detail.html', {
        'business': business,
        'services': services,
        'form': form,
    })


@owner_required
def dashboard(request):
    """Create or edit the owner's own car wash."""
    business = _owner_business(request.user)
    if request.method == 'POST':
        # request.FILES is included so a new photo can replace the old one.
        form = BusinessForm(request.POST, request.FILES, instance=business)
        if form.is_valid():
            saved = form.save(commit=False)
            saved.owner = request.user
            saved.save()
            messages.success(request, 'Your car wash was saved.')
            return redirect('businesses:dashboard')
    else:
        form = BusinessForm(instance=business)

    return render(request, 'businesses/dashboard.html', {
        'form': form,
        'business': business,
    })


@owner_required
def service_create(request):
    business = _owner_business(request.user)
    if business is None:
        messages.error(request, 'Create your car wash before adding services.')
        return redirect('businesses:dashboard')

    form = ServiceForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        service = form.save(commit=False)
        service.business = business
        service.save()
        messages.success(request, 'Service added.')
        return redirect('businesses:dashboard')

    return render(request, 'businesses/service_form.html', {
        'form': form,
        'title': 'Add a service',
    })


@owner_required
def service_edit(request, pk):
    # business__owner=request.user means an owner cannot edit someone else's service.
    service = get_object_or_404(Service, pk=pk, business__owner=request.user)
    form = ServiceForm(request.POST or None, instance=service)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Service saved.')
        return redirect('businesses:dashboard')

    return render(request, 'businesses/service_form.html', {
        'form': form,
        'title': 'Edit service',
    })


@owner_required
def service_delete(request, pk):
    service = get_object_or_404(Service, pk=pk, business__owner=request.user)
    if service.bookings.exists():
        messages.error(request, 'This service has bookings, so it cannot be deleted.')
        return redirect('businesses:dashboard')
    if request.method == 'POST':
        service.delete()
        messages.success(request, 'Service deleted.')
        return redirect('businesses:dashboard')

    return render(request, 'businesses/service_confirm_delete.html', {
        'service': service,
    })


@owner_required
def owner_bookings(request):
    business = _owner_business(request.user)
    bookings = []
    if business is not None:
        bookings = business.bookings.select_related('customer', 'service')
    return render(request, 'businesses/owner_bookings.html', {
        'business': business,
        'bookings': bookings,
    })


@owner_required
@require_POST
def update_booking_status(request, pk):
    business = _owner_business(request.user)
    if business is None:
        messages.error(request, 'Create your car wash first.')
        return redirect('businesses:dashboard')

    booking = get_object_or_404(Booking, pk=pk, business=business)
    status = request.POST.get('status')
    allowed = {
        Booking.STATUS_CONFIRMED,
        Booking.STATUS_COMPLETED,
        Booking.STATUS_CANCELLED,
    }
    if status not in allowed:
        messages.error(request, 'Choose Confirmed, Completed, or Cancelled.')
    else:
        booking.status = status
        booking.save()
        messages.success(request, 'Booking status updated.')
    return redirect('businesses:owner_bookings')
