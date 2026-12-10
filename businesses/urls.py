from django.urls import path

from . import views

app_name = 'businesses'

urlpatterns = [
    path('', views.home, name='home'),
    path('business/<int:pk>/', views.detail, name='detail'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/services/new/', views.service_create, name='service_create'),
    path('dashboard/services/<int:pk>/edit/', views.service_edit, name='service_edit'),
    path('dashboard/services/<int:pk>/delete/', views.service_delete, name='service_delete'),
    path('dashboard/bookings/', views.owner_bookings, name='owner_bookings'),
    path(
        'dashboard/bookings/<int:pk>/status/',
        views.update_booking_status,
        name='update_booking_status',
    ),
]
