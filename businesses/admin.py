from django.contrib import admin

from .models import Business, Service


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ('name', 'neighborhood', 'phone', 'owner', 'opening_time', 'closing_time')
    list_filter = ('neighborhood',)
    search_fields = ('name', 'address', 'phone', 'owner__username')


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'business', 'price', 'duration_minutes')
    list_filter = ('business',)
    search_fields = ('name', 'business__name')
