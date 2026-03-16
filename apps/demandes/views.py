from django.utils import timezone
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.demandes.models import DemandeClient
from apps.demandes.serializers import DemandeCreateSerializer, DemandeSerializer
from apps.users.permissions import IsAdminOrAgent, IsClient


class DemandeViewSet(viewsets.ModelViewSet):
    queryset = DemandeClient.objects.select_related(
        'client__user', 'contrat', 'traite_par',
    ).all()

    def get_serializer_class(self):
        if self.action == 'create':
            return DemandeCreateSerializer
        return DemandeSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        if self.action == 'create':
            return [IsClient()]
        if self.action in ('update', 'partial_update'):
            return [IsAdminOrAgent()]
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == 'client':
            qs = qs.filter(client__user=self.request.user)
        return qs

    def perform_update(self, serializer):
        serializer.save(
            traite_par=self.request.user,
            traite_le=timezone.now(),
        )
