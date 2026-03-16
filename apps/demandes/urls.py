from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.demandes.views import DemandeViewSet

router = DefaultRouter()
router.register('', DemandeViewSet, basename='demande')

urlpatterns = [
    path('', include(router.urls)),
]
