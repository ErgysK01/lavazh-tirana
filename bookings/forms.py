from datetime import datetime, timedelta

from django import forms
from django.utils import timezone

from businesses.models import Service

from .models import Booking


class BookingForm(forms.Form):
    """Customer booking form.

    A booking is accepted only when all of these are true:
    - the start time is not in the past
    - the wash starts after opening and finishes by closing time
    - the time does not overlap a booking that is still active
    """

    service = forms.ModelChoiceField(queryset=Service.objects.none())
    date = forms.DateField(
        widget=forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
        input_formats=['%Y-%m-%d'],
    )
    time = forms.TimeField(
        widget=forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
        input_formats=['%H:%M', '%H:%M:%S'],
    )
    plate_number = forms.CharField(
        max_length=20,
        label='Car plate number',
        widget=forms.TextInput(attrs={'placeholder': 'AA 123 BB'}),
    )

    def __init__(self, *args, business=None, **kwargs):
        self.business = business
        super().__init__(*args, **kwargs)
        services = business.services.all() if business is not None else Service.objects.none()
        self.fields['service'].queryset = services
        self.fields['service'].empty_label = 'Choose a service'
        # The browser can block past dates. The server still checks this.
        self.fields['date'].widget.attrs['min'] = timezone.localdate().isoformat()

    def clean_plate_number(self):
        plate = ' '.join(self.cleaned_data['plate_number'].upper().split())
        if len(plate) < 4:
            raise forms.ValidationError('Enter the car plate number, for example AA 123 BB.')
        return plate

    def clean(self):
        cleaned = super().clean()
        service = cleaned.get('service')
        date = cleaned.get('date')
        slot_time = cleaned.get('time')
        if not service or not date or not slot_time or self.business is None:
            return cleaned

        tz = timezone.get_current_timezone()
        start = timezone.make_aware(datetime.combine(date, slot_time), tz)
        end = start + timedelta(minutes=service.duration_minutes)

        if start <= timezone.now():
            raise forms.ValidationError('You cannot book a time in the past.')

        if slot_time < self.business.opening_time:
            opening = self.business.opening_time.strftime('%H:%M')
            raise forms.ValidationError(
                f'This car wash opens at {opening}. Choose a later time.'
            )

        closing_dt = timezone.make_aware(datetime.combine(date, self.business.closing_time), tz)
        if end > closing_dt:
            closing = self.business.closing_time.strftime('%H:%M')
            raise forms.ValidationError(
                f'This service takes {service.duration_minutes} minutes and would finish '
                f'after closing time ({closing}). Choose an earlier time.'
            )

        # Cancelled bookings do not block the time. Every other status does.
        existing = (
            Booking.objects.filter(business=self.business, date=date)
            .exclude(status=Booking.STATUS_CANCELLED)
            .select_related('service')
        )
        for other in existing:
            other_start = timezone.make_aware(datetime.combine(date, other.time), tz)
            other_end = other_start + timedelta(minutes=other.service.duration_minutes)
            if start < other_end and other_start < end:
                raise forms.ValidationError(
                    'That time is already booked for this car wash. Please choose another time.'
                )

        return cleaned
