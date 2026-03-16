from django.db.models import Count
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.clients.models import Client
from apps.clients.serializers import ClientCreateSerializer, ClientSerializer
from apps.users.permissions import IsAdmin, IsAdminOrAgent, IsAdminOrDirection


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.select_related('user').all()
    serializer_class = ClientSerializer

    def create(self, request, *args, **kwargs):
        serializer = ClientCreateSerializer(
            data=request.data,
            context={'request': request},
        )
        serializer.is_valid(raise_exception=True)
        client = serializer.save()
        response_serializer = ClientSerializer(
            client,
            context={'request': request},
        )
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'contrats'):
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

    @action(detail=True, methods=['get'])
    def contrats(self, request, pk=None):
        client = self.get_object()
        contrats = (
            client.contrats
            .select_related('type_assurance')
            .annotate(nb_paiements=Count('paiements'))
            .values(
                'numero', 'type_assurance__label', 'montant_total',
                'date_debut', 'date_fin', 'statut', 'nb_paiements',
            )
        )
        data = [
            {
                'numero': c['numero'],
                'type_assurance_label': c['type_assurance__label'],
                'montant_total': c['montant_total'],
                'date_debut': c['date_debut'],
                'date_fin': c['date_fin'],
                'statut': c['statut'],
                'nb_paiements': c['nb_paiements'],
            }
            for c in contrats
        ]
        return Response(data)
