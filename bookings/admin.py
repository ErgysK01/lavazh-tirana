from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'plate_number',
        'customer',
        'business',
        'service',
        'date',
        'time',
        'status',
        'created_at',
    )
    list_filter = ('status', 'date', 'business')
    search_fields = ('plate_number', 'customer__username', 'business__name')
