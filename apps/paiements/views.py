from django.http import FileResponse
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.clients.models import Client
from apps.paiements.models import Paiement
from apps.paiements.pdf import generate_recu_paiement
from apps.paiements.score import calculate_score
from apps.paiements.serializers import PaiementCreateSerializer, PaiementSerializer
from apps.users.audit import log_action
from apps.users.permissions import IsAdmin, IsAdminOrAgent


class PaiementViewSet(viewsets.ModelViewSet):
    queryset = Paiement.objects.select_related(
        'contrat__client__user', 'contrat__type_assurance', 'created_by',
    ).all()
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['contrat__numero', 'contrat__client__user__first_name', 'contrat__client__user__last_name']
    ordering_fields = ['date_paiement', 'montant_verse']
    ordering = ['-date_paiement']

    def get_serializer_class(self):
        if self.action == 'create':
            return PaiementCreateSerializer
        return PaiementSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        if self.action in ('create', 'recu'):
            return [IsAdminOrAgent()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        paiement = serializer.save()
        log_action(self.request.user, 'create', 'Paiement', paiement.id, self.request)

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == 'client':
            qs = qs.filter(contrat__client__user=self.request.user)
        statut = self.request.query_params.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        methode = self.request.query_params.get('methode')
        if methode:
            qs = qs.filter(methode=methode)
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

    @action(detail=True, methods=['get'])
    def recu(self, request, pk=None):
        paiement = self.get_object()
        log_action(request.user, 'export', 'Paiement', paiement.id, request,
                   details={'type': 'recu_pdf'})
        pdf_buffer = generate_recu_paiement(paiement)
        filename = f"recu_paiement_{paiement.contrat.numero}_{paiement.id}.pdf"
        return FileResponse(
            pdf_buffer,
            content_type='application/pdf',
            filename=filename,
            as_attachment=True,
        )
