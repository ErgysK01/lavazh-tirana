from datetime import datetime

from django.conf import settings
from django.db import models
from django.utils import timezone

from businesses.models import Business, Service


class Booking(models.Model):
    """A customer reserves one service at one car wash."""

    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_COMPLETED = 'completed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    # PROTECT so a service that already has bookings cannot be deleted by accident.
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name='bookings',
    )
    date = models.DateField()
    time = models.TimeField()
    plate_number = models.CharField(max_length=20)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-time']

    def __str__(self):
        return f'{self.plate_number} on {self.date} {self.time:%H:%M}'

    def starts_at(self):
        """The booking date and time as a timezone-aware datetime."""
        start = datetime.combine(self.date, self.time)
        return timezone.make_aware(start, timezone.get_current_timezone())

    def can_cancel(self):
        """Customers can cancel a booking that has not started yet."""
        if self.status not in (self.STATUS_PENDING, self.STATUS_CONFIRMED):
            return False
        return self.starts_at() > timezone.now()
