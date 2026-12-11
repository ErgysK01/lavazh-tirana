from decimal import Decimal
from urllib.parse import quote

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

NEIGHBORHOODS = [
    ('Blloku', 'Blloku'),
    ('Komuna e Parisit', 'Komuna e Parisit'),
    ('Don Bosko', 'Don Bosko'),
    ('Kombinat', 'Kombinat'),
    ('Lapraka', 'Lapraka'),
    ('Ali Demi', 'Ali Demi'),
]


class Business(models.Model):
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='business',
    )
    name = models.CharField(max_length=150)
    description = models.TextField()
    address = models.CharField(max_length=255)
    neighborhood = models.CharField(max_length=100, choices=NEIGHBORHOODS)
    phone = models.CharField(max_length=20)
    opening_time = models.TimeField()
    closing_time = models.TimeField()
    image = models.ImageField(upload_to='businesses/')
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('-90')), MaxValueValidator(Decimal('90'))],
        help_text='North–south position. Tirana is about 41.33.',
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('-180')), MaxValueValidator(Decimal('180'))],
        help_text='East–west position. Tirana is about 19.82.',
    )

    class Meta:
        verbose_name_plural = 'businesses'
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def has_map(self):
        return self.latitude is not None and self.longitude is not None

    @property
    def google_maps_url(self):
        if not self.has_map:
            return ''
        return (
            'https://www.google.com/maps/search/?api=1&query='
            f'{self.latitude},{self.longitude}'
        )

    @property
    def maps_url(self):
        if not self.has_map:
            return ''
        return (
            'https://maps.apple.com/?ll='
            f'{self.latitude},{self.longitude}&q={quote(self.name)}'
        )

    @property
    def map_embed_url(self):
        if not self.has_map:
            return ''
        latitude = float(self.latitude)
        longitude = float(self.longitude)
        west = longitude - 0.008
        south = latitude - 0.006
        east = longitude + 0.008
        north = latitude + 0.006
        return (
            'https://www.openstreetmap.org/export/embed.html'
            f'?bbox={west},{south},{east},{north}&layer=mapnik'
            f'&marker={latitude},{longitude}'
        )


class Service(models.Model):
    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name='services',
    )
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.PositiveIntegerField(
        validators=[MinValueValidator(0)],
        help_text='Price in Albanian Lek',
    )
    duration_minutes = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(240)],
        help_text='How long the wash takes, in minutes',
    )

    class Meta:
        ordering = ['price', 'name']

    def __str__(self):
        return f'{self.name} ({self.price} L)'
