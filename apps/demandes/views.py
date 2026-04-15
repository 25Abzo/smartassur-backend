from django.utils import timezone
from rest_framework import filters, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.demandes.models import DemandeClient
from apps.demandes.serializers import DemandeCreateSerializer, DemandeSerializer
from apps.users.permissions import IsAdminOrAgent, IsClient


class DemandeViewSet(viewsets.ModelViewSet):
    queryset = DemandeClient.objects.select_related(
        'client__user', 'contrat', 'traite_par',
    ).all()
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['client__user__first_name', 'client__user__last_name', 'description']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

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
        statut = self.request.query_params.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        type_demande = self.request.query_params.get('type_demande')
        if type_demande:
            qs = qs.filter(type_demande=type_demande)
        return qs

    def perform_update(self, serializer):
        serializer.save(
            traite_par=self.request.user,
            traite_le=timezone.now(),
        )
