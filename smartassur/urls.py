from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.views import RateLimitedTokenObtainPairView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth JWT (rate limited)
    path('api/auth/login/', RateLimitedTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Apps
    path('api/v1/users/', include('apps.users.urls')),
    path('api/v1/clients/', include('apps.clients.urls')),
    path('api/v1/contrats/', include('apps.contrats.urls')),
    path('api/v1/paiements/', include('apps.paiements.urls')),
    path('api/v1/demandes/', include('apps.demandes.urls')),
    path('api/v1/analytics/', include('apps.analytics.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
