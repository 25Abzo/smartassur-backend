from django.db.models import Count
from rest_framework import filters, parsers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.clients.models import Client
from apps.clients.serializers import ClientCreateSerializer, ClientSerializer
from apps.users.audit import log_action
from apps.users.permissions import IsAdmin, IsAdminAgentOrDirection, IsAdminOrAgent


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.select_related('user').all()
    serializer_class = ClientSerializer
    parser_classes = [parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'telephone']
    ordering_fields = ['user__first_name', 'user__last_name', 'date_inscription']
    ordering = ['-date_inscription']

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
        log_action(request.user, 'create', 'Client', client.id, request)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    def perform_update(self, serializer):
        client = serializer.save()
        log_action(self.request.user, 'update', 'Client', client.id, self.request)

    def perform_destroy(self, instance):
        pk = instance.id
        super().perform_destroy(instance)
        log_action(self.request.user, 'delete', 'Client', pk, self.request)

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'contrats', 'demandes'):
            return [IsAdminAgentOrDirection()]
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
                'id', 'numero', 'type_assurance__label', 'montant_total',
                'date_debut', 'date_fin', 'statut', 'nb_paiements',
            )
        )
        data = [
            {
                'id': c['id'],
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

    @action(detail=True, methods=['get'])
    def demandes(self, request, pk=None):
        client = self.get_object()
        demandes = (
            client.demandes
            .select_related('contrat', 'traite_par')
            .values(
                'id', 'type_demande', 'description', 'statut',
                'created_at', 'contrat__numero', 'traite_par__first_name',
                'traite_par__last_name', 'traite_le',
            )
        )
        data = [
            {
                'id': d['id'],
                'type_demande': d['type_demande'],
                'description': d['description'],
                'statut': d['statut'],
                'created_at': d['created_at'],
                'contrat_numero': d['contrat__numero'],
                'traite_par_nom': (
                    f"{d['traite_par__first_name']} {d['traite_par__last_name']}"
                    if d['traite_par__first_name'] else None
                ),
                'traite_le': d['traite_le'],
            }
            for d in demandes
        ]
        return Response(data)
