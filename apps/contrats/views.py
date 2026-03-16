from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.contrats.models import Contrat, TypeAssurance
from apps.contrats.serializers import (
    ContratCreateSerializer,
    ContratSerializer,
    TypeAssuranceSerializer,
)
from apps.users.permissions import IsAdmin, IsAdminOrAgent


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
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == 'client':
            qs = qs.filter(client__user=self.request.user)
        return qs
