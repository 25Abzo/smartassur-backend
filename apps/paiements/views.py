from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.clients.models import Client
from apps.paiements.models import Paiement
from apps.paiements.score import calculate_score
from apps.paiements.serializers import PaiementCreateSerializer, PaiementSerializer
from apps.users.permissions import IsAdmin, IsAdminOrAgent


class PaiementViewSet(viewsets.ModelViewSet):
    queryset = Paiement.objects.select_related(
        'contrat__client__user', 'created_by',
    ).all()

    def get_serializer_class(self):
        if self.action == 'create':
            return PaiementCreateSerializer
        return PaiementSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        if self.action == 'create':
            return [IsAdminOrAgent()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == 'client':
            qs = qs.filter(contrat__client__user=self.request.user)
        return qs

    @action(detail=False, url_path='score/(?P<client_id>[^/.]+)')
    def score_risque(self, request, client_id=None):
        client = Client.objects.get(pk=client_id)
        score, niveau = calculate_score(client)
        return Response({
            'client_id': client.id,
            'score': str(score),
            'niveau': niveau,
        })
