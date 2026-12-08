from django.contrib import admin
from django.urls import include, path

from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),
    path('wardrobe/', include('wardrobe.urls')),
    path('worth-to-buy/', include('worth_to_buy_analyzer.urls')),  # Modul 2
    path('carbon/', include('carbon_footprint.urls')),           # Modul 3
    path('lifecycle/', include('lifecycle.urls')),               # Modul 4
    path('dashboard/', include('dashboard.urls')),              # Modul 5

    # API URLs
    path('api/v1/dashboard/', include('dashboard.api_urls')),
]
