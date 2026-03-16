from rest_framework import status, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.users.audit import log_action
from apps.users.models import AuditLog, User
from apps.users.permissions import IsAdmin
from apps.users.serializers import (
    AuditLogSerializer,
    UserCreateSerializer,
    UserSerializer,
    UserUpdateSerializer,
)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        if self.action in ('update', 'partial_update'):
            return UserUpdateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action == 'retrieve':
            return [IsAuthenticated()]
        return [IsAdmin()]

    def perform_create(self, serializer):
        user = serializer.save()
        log_action(self.request.user, 'create', 'User', user.id, self.request)

    def perform_update(self, serializer):
        user = serializer.save()
        log_action(self.request.user, 'update', 'User', user.id, self.request)


class AuditLogPagination(PageNumberPagination):
    page_size = 50


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related('user').all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdmin]
    pagination_class = AuditLogPagination

    def get_queryset(self):
        qs = super().get_queryset()
        user_id = self.request.query_params.get('user_id')
        action = self.request.query_params.get('action')
        entity_type = self.request.query_params.get('entity_type')
        if user_id:
            qs = qs.filter(user_id=user_id)
        if action:
            qs = qs.filter(action=action)
        if entity_type:
            qs = qs.filter(entity_type=entity_type)
        return qs
