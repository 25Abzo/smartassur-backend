from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.users.views import AuditLogViewSet, UserViewSet

router = DefaultRouter()
router.register('audit-logs', AuditLogViewSet, basename='audit-log')
router.register('', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
]
