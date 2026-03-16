from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.clients.models import Client
from apps.clients.serializers import ClientCreateSerializer, ClientSerializer
from apps.users.permissions import IsAdmin, IsAdminOrAgent, IsAdminOrDirection


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.select_related('user').all()

    def get_serializer_class(self):
        if self.action == 'create':
            return ClientCreateSerializer
        return ClientSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAdminOrAgent() | IsAdminOrDirection()]
        if self.action in ('create', 'update', 'partial_update'):
            return [IsAdminOrAgent()]
        if self.action == 'destroy':
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == 'client':
            qs = qs.filter(user=self.request.user)
        return qs
