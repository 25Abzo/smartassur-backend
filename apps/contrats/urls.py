from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.contrats.views import ContratViewSet, TypeAssuranceViewSet

router = DefaultRouter()
router.register('types', TypeAssuranceViewSet, basename='type-assurance')
router.register('', ContratViewSet, basename='contrat')

urlpatterns = [
    path('', include(router.urls)),
]
