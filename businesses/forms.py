from django import forms

from .models import Business, Service


class Html5TimeInput(forms.TimeInput):
    """Time field that works with the browser's time picker."""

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
            'phone',
            'opening_time',
            'closing_time',
            'image',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'opening_time': Html5TimeInput(),
            'closing_time': Html5TimeInput(),
        }
        labels = {
            'neighborhood': 'Neighborhood in Tirana',
            'opening_time': 'Opening time',
            'closing_time': 'Closing time',
            'image': 'Photo',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # On edit, the owner can keep the photo they already uploaded.
        if self.instance.pk:
            self.fields['image'].required = False
        self.fields['image'].error_messages['required'] = 'Please add a photo of the car wash.'
        self.fields['phone'].help_text = 'Example: 069 123 4567'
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
