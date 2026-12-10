"""Site addresses for LavazhTirana."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'LavazhTirana admin'
admin.site.site_title = 'LavazhTirana'
admin.site.index_title = 'Manage car washes, services, and bookings'

urlpatterns = [
    path('', include('businesses.urls')),
    path('accounts/', include('accounts.urls')),
    path('bookings/', include('bookings.urls')),
    path('admin/', admin.site.urls),
]

# During development, let the dev server show uploaded photos.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
