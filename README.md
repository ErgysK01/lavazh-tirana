# LavazhTirana

LavazhTirana is a website where car wash businesses in Tirana register and list their services and prices, and customers browse the car washes and book a time to wash their car.

## Main features

- Customer registration and booking
- Business owner dashboard for managing services and bookings
- Django admin panel

## Built with

Python, Django, SQLite, HTML, and CSS.

## Install and run locally

From the project folder:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Open http://127.0.0.1:8000/

`python manage.py seed` loads 6 car washes, their services, and the test accounts below. If you run it again, it does nothing.

To start over, stop the server, delete `db.sqlite3` and the `media` folder, then run `migrate` and `seed` again.

## Test accounts

These passwords are for this local student project only.

| Username | Password | What it is |
| --- | --- | --- |
| user | user123 | Customer. Has one sample booking at Shine Blloku. |
| owner | owner123 | Business owner of Shine Blloku. |
| admin | admin | Admin. Open http://127.0.0.1:8000/admin/ |

The other five car washes also have owners so each business has one owner. They all use the password `owner123`:

- `owner_paris` — Paris Clean
- `owner_donbosko` — Don Bosko Wash
- `owner_kombinat` — Kombinat Express
- `owner_lapraka` — Lapraka Fresh
- `owner_alidemi` — Ali Demi Premium

## What you can do

- Home page: search by name and filter by neighborhood (Blloku, Komuna e Parisit, Don Bosko, Kombinat, Lapraka, Ali Demi).
- Car wash page: address, phone, opening hours, services with price and duration, and a booking form.
- A booking must be inside opening hours, cannot be in the past, and cannot overlap a time that is already booked.
- My bookings: status is Pending, Confirmed, Completed, or Cancelled. Upcoming bookings can be cancelled.
- Owner dashboard: edit the car wash, add or edit or delete services, and change booking status.
- A customer who opens the dashboard is sent back to the home page.
