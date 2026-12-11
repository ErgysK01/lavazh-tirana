from datetime import datetime, timedelta
from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from accounts.models import User
from bookings.models import Booking
from businesses.models import Business, Service

CUSTOMER_PASSWORD = 'user123'
OWNER_PASSWORD = 'owner123'
ADMIN_PASSWORD = 'admin'
SAMPLE_PHOTOS = Path(__file__).resolve().parents[2] / 'sample_photos'

WASHES = [
    {
        'username': 'owner',
        'name': 'Shine Blloku',
        'description': 'A small car wash in Blloku. We wash cars by hand and vacuum the inside.',
        'address': 'Rruga Ismail Qemali 12, Tirana',
        'neighborhood': 'Blloku',
        'phone': '068 111 2233',
        'opening': '08:00',
        'closing': '20:00',
        'latitude': '41.318720',
        'longitude': '19.819480',
        'photo': 'shine-blloku.jpg',
        'color': (29, 78, 137),
        'services': [
            ('Exterior wash', 'Soap and rinse for the outside of the car.', 500, 20),
            ('Interior cleaning', 'Vacuum seats and wipe the dashboard.', 700, 30),
            ('Full wash', 'Exterior wash plus a full interior clean.', 1200, 45),
            ('Wax and polish', 'Wash and a light wax so the paint shines.', 1800, 50),
        ],
    },
    {
        'username': 'owner_paris',
        'name': 'Paris Clean',
        'description': 'Neighborhood car wash near Komuna e Parisit. Quick exterior and full interior cleaning.',
        'address': 'Rruga Abdyl Frashëri 45, Tirana',
        'neighborhood': 'Komuna e Parisit',
        'phone': '069 222 3344',
        'opening': '07:30',
        'closing': '19:30',
        'latitude': '41.323860',
        'longitude': '19.812240',
        'photo': 'paris-clean.jpg',
        'color': (15, 110, 86),
        'services': [
            ('Exterior wash', 'Fast outside wash.', 450, 20),
            ('Interior cleaning', 'Vacuum and windows.', 650, 25),
            ('Full wash', 'Outside and inside, ready for the day.', 1100, 40),
        ],
    },
    {
        'username': 'owner_donbosko',
        'name': 'Don Bosko Wash',
        'description': 'Family car wash in Don Bosko. Open late, with engine wash and full packages.',
        'address': 'Rruga Don Bosko 8, Tirana',
        'neighborhood': 'Don Bosko',
        'phone': '068 333 4455',
        'opening': '08:00',
        'closing': '21:00',
        'latitude': '41.323480',
        'longitude': '19.834260',
        'photo': 'don-bosko-wash.jpg',
        'color': (138, 75, 8),
        'services': [
            ('Exterior wash', 'Outside wash with wheel rinse.', 400, 15),
            ('Interior cleaning', 'Seats, mats, and dashboard.', 600, 30),
            ('Engine wash', 'Degrease and rinse the engine bay.', 900, 25),
            ('Full wash', 'Exterior, interior, and mats.', 1300, 50),
        ],
    },
    {
        'username': 'owner_kombinat',
        'name': 'Kombinat Express',
        'description': 'Fast and cheap washes for people who live in Kombinat.',
        'address': 'Rruga Kombinat 20, Tirana',
        'neighborhood': 'Kombinat',
        'phone': '069 444 5566',
        'opening': '08:00',
        'closing': '18:00',
        'latitude': '41.331240',
        'longitude': '19.769180',
        'photo': 'kombinat-express.jpg',
        'color': (107, 45, 91),
        'services': [
            ('Exterior wash', 'Quick outside rinse and dry.', 350, 15),
            ('Interior cleaning', 'Short vacuum of the cabin.', 500, 20),
            ('Full wash', 'Exterior plus interior at a low price.', 900, 35),
        ],
    },
    {
        'username': 'owner_lapraka',
        'name': 'Lapraka Fresh',
        'description': 'Lapraka car wash with vacuum, full wash, and a simple ceramic coat.',
        'address': 'Rruga e Kavajës 110, Tirana',
        'neighborhood': 'Lapraka',
        'phone': '068 555 6677',
        'opening': '09:00',
        'closing': '19:00',
        'latitude': '41.328150',
        'longitude': '19.793420',
        'photo': 'lapraka-fresh.jpg',
        'color': (31, 75, 58),
        'services': [
            ('Exterior wash', 'Hand wash and dry.', 500, 20),
            ('Vacuum', 'Cabin vacuum only.', 300, 15),
            ('Full wash', 'Outside wash and interior vacuum.', 1000, 40),
            ('Ceramic coat', 'Wash plus a basic ceramic spray coat.', 2500, 60),
        ],
    },
    {
        'username': 'owner_alidemi',
        'name': 'Ali Demi Premium',
        'description': 'Premium wash in Ali Demi. Higher prices and a longer interior cleaning.',
        'address': 'Rruga Ali Demi 3, Tirana',
        'neighborhood': 'Ali Demi',
        'phone': '069 666 7788',
        'opening': '08:00',
        'closing': '20:00',
        'latitude': '41.329650',
        'longitude': '19.848120',
        'photo': 'ali-demi-premium.jpg',
        'color': (61, 79, 124),
        'services': [
            ('Exterior wash', 'Careful outside wash and tire shine.', 600, 25),
            ('Interior cleaning', 'Deep vacuum, plastics, and windows.', 800, 30),
            ('Full wash', 'Premium exterior and interior package.', 1500, 45),
        ],
    },
]


def _sample_photo(filename, name, color):
    path = SAMPLE_PHOTOS / filename
    if path.exists():
        return ContentFile(path.read_bytes(), name=filename)
    return _photo(name, color)


def _photo(name, color):
    image = Image.new('RGB', (800, 480), color)
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.load_default(size=42)
    except TypeError:
        font = ImageFont.load_default()
    draw.text((40, 200), name, fill='white', font=font)
    buffer = BytesIO()
    image.save(buffer, format='PNG')
    return ContentFile(buffer.getvalue(), name='photo.png')


def _clock(value):
    return datetime.strptime(value, '%H:%M').time()


class Command(BaseCommand):
    help = 'Create sample car washes, services, and test accounts.'

    def handle(self, *args, **options):
        if User.objects.filter(username='admin').exists():
            self.stdout.write('Sample data already exists. Nothing was changed.')
            return

        admin = User.objects.create_superuser(
            username='admin',
            email='admin@lavazhtirana.al',
            password=ADMIN_PASSWORD,
            role=User.ROLE_CUSTOMER,
        )
        customer = User.objects.create_user(
            username='user',
            email='user@lavazhtirana.al',
            password=CUSTOMER_PASSWORD,
            role=User.ROLE_CUSTOMER,
        )

        first_business = None
        first_service = None
        for item in WASHES:
            owner = User.objects.create_user(
                username=item['username'],
                email=f"{item['username']}@lavazhtirana.al",
                password=OWNER_PASSWORD,
                role=User.ROLE_OWNER,
            )
            business = Business.objects.create(
                owner=owner,
                name=item['name'],
                description=item['description'],
                address=item['address'],
                neighborhood=item['neighborhood'],
                phone=item['phone'],
                opening_time=_clock(item['opening']),
                closing_time=_clock(item['closing']),
                latitude=item['latitude'],
                longitude=item['longitude'],
            )
            photo = _sample_photo(item['photo'], item['name'], item['color'])
            business.image.save(item['photo'], photo, save=True)

            for name, description, price, minutes in item['services']:
                service = Service.objects.create(
                    business=business,
                    name=name,
                    description=description,
                    price=price,
                    duration_minutes=minutes,
                )
                if first_service is None:
                    first_service = service
            if first_business is None:
                first_business = business

        tomorrow = timezone.localdate() + timedelta(days=1)
        Booking.objects.create(
            customer=customer,
            business=first_business,
            service=first_service,
            date=tomorrow,
            time=_clock('10:00'),
            plate_number='TR 1234 A',
            status=Booking.STATUS_PENDING,
        )

        self.stdout.write(self.style.SUCCESS('Sample data created.'))
        self.stdout.write(f'Admin:    admin / {ADMIN_PASSWORD}')
        self.stdout.write(f'Customer: user / {CUSTOMER_PASSWORD}')
        self.stdout.write(f'Owner:    owner / {OWNER_PASSWORD}  (Shine Blloku)')
        self.stdout.write('Other owners use the same password: owner_paris, owner_donbosko, owner_kombinat, owner_lapraka, owner_alidemi')
        self.stdout.write(f'Admin id {admin.pk} is the Django superuser.')
