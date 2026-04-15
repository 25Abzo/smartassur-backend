from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.contrats.models import Contrat, TypeAssurance
from apps.contrats.serializers import (
    ContratCreateSerializer,
    ContratSerializer,
    TypeAssuranceSerializer,
)
from apps.users.audit import log_action
from apps.users.permissions import IsAdmin, IsAdminAgentOrDirection, IsAdminOrAgent


class TypeAssuranceViewSet(viewsets.ModelViewSet):
    queryset = TypeAssurance.objects.all()
    serializer_class = TypeAssuranceSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        return [IsAdmin()]


class ContratViewSet(viewsets.ModelViewSet):
    queryset = Contrat.objects.select_related(
        'client__user', 'type_assurance', 'created_by',
    ).all()
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['numero', 'client__user__first_name', 'client__user__last_name']
    ordering_fields = ['date_debut', 'date_fin', 'montant_total']
    ordering = ['-date_debut']

    def get_serializer_class(self):
        if self.action == 'create':
            return ContratCreateSerializer
        return ContratSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        if self.action in ('create', 'update', 'partial_update'):
            return [IsAdminOrAgent()]
        if self.action == 'destroy':
            return [IsAdmin()]
        if self.action == 'paiements':
            return [IsAdminAgentOrDirection()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        contrat = serializer.save()
        log_action(self.request.user, 'create', 'Contrat', contrat.id, self.request)

    def perform_update(self, serializer):
        contrat = serializer.save()
        log_action(self.request.user, 'update', 'Contrat', contrat.id, self.request)

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == 'client':
            qs = qs.filter(client__user=self.request.user)
        statut = self.request.query_params.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs

    @action(detail=True, methods=['get'])
    def paiements(self, request, pk=None):
        contrat = self.get_object()
        paiements = contrat.paiements.values(
            'id', 'montant_verse', 'date_paiement', 'methode',
            'statut', 'jours_retard',
        )
        return Response(list(paiements))
