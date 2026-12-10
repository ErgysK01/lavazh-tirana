from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import User

from .models import Booking


@login_required
def my_bookings(request):
    if request.user.role != User.ROLE_CUSTOMER:
        messages.error(request, 'Only customers have a bookings page.')
        return redirect('businesses:home')

    bookings = request.user.bookings.select_related('business', 'service')
    return render(request, 'bookings/my_bookings.html', {'bookings': bookings})


@login_required
@require_POST
def cancel_booking(request, pk):
    # customer=request.user stops a person from cancelling someone else's booking.
    booking = get_object_or_404(Booking, pk=pk, customer=request.user)
    if not booking.can_cancel():
        messages.error(request, 'This booking cannot be cancelled.')
    else:
        booking.status = Booking.STATUS_CANCELLED
        booking.save()
        messages.success(request, 'Booking cancelled.')
    return redirect('bookings:my_bookings')
