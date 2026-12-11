from django import forms

from .models import Business, Service


class Html5TimeInput(forms.TimeInput):
    input_type = 'time'

    def __init__(self, **kwargs):
        kwargs.setdefault('format', '%H:%M')
        super().__init__(**kwargs)


class BusinessForm(forms.ModelForm):
    class Meta:
        model = Business
        fields = [
            'name',
            'description',
            'address',
            'neighborhood',
            'latitude',
            'longitude',
            'phone',
            'opening_time',
            'closing_time',
            'image',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'opening_time': Html5TimeInput(),
            'closing_time': Html5TimeInput(),
            'latitude': forms.NumberInput(attrs={'step': '0.000001'}),
            'longitude': forms.NumberInput(attrs={'step': '0.000001'}),
        }
        labels = {
            'neighborhood': 'Neighborhood in Tirana',
            'latitude': 'Map latitude',
            'longitude': 'Map longitude',
            'opening_time': 'Opening time',
            'closing_time': 'Closing time',
            'image': 'Photo',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['image'].required = False
        self.fields['image'].error_messages['required'] = 'Please add a photo of the car wash.'
        self.fields['phone'].help_text = 'Example: 069 123 4567'
        self.fields['latitude'].required = True
        self.fields['longitude'].required = True
        self.fields['latitude'].help_text = 'Tirana is about 41.327000. This pin opens in Maps.'
        self.fields['longitude'].help_text = 'Tirana is about 19.818000.'
        for name in ('opening_time', 'closing_time'):
            self.fields[name].input_formats = ['%H:%M', '%H:%M:%S']

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        if not any(character.isdigit() for character in phone):
            raise forms.ValidationError('Enter a phone number, for example 069 123 4567.')
        return phone

    def clean(self):
        cleaned = super().clean()
        opening = cleaned.get('opening_time')
        closing = cleaned.get('closing_time')
        if opening and closing and closing <= opening:
            raise forms.ValidationError('Closing time must be later than opening time.')
        return cleaned


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['name', 'description', 'price', 'duration_minutes']
        labels = {
            'price': 'Price (Lek)',
            'duration_minutes': 'Duration (minutes)',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
