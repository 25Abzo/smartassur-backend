from datetime import timedelta
from decimal import Decimal

from django.db.models import Sum
from django.http import FileResponse
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.clients.models import Client
from apps.contrats.models import Contrat
from apps.paiements.models import Paiement
from apps.users.permissions import IsAdmin, IsAdminAgentOrDirection, IsAdminOrDirection


class KPIsView(APIView):
    permission_classes = [IsAdminAgentOrDirection]

    def get(self, request):
        now = timezone.now()
        debut_mois = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        debut_annee = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        dans_30j = now.date() + timedelta(days=30)

        total_paiements = Paiement.objects.count()
        paiements_en_attente = Paiement.objects.filter(statut='en_attente').count()
        taux_impayes = (
            round(paiements_en_attente / total_paiements * 100, 1)
            if total_paiements > 0 else 0
        )

        return Response({
            'total_clients': Client.objects.count(),
            'total_contrats_actifs': Contrat.objects.filter(statut='actif').count(),
            'ca_mensuel': (
                Paiement.objects
                .filter(statut='validé', date_paiement__gte=debut_mois)
                .aggregate(total=Sum('montant_verse'))['total']
                or Decimal('0')
            ),
            'ca_annuel': (
                Paiement.objects
                .filter(statut='validé', date_paiement__gte=debut_annee)
                .aggregate(total=Sum('montant_verse'))['total']
                or Decimal('0')
            ),
            'taux_impayes': taux_impayes,
            'contrats_expirant_30j': (
                Contrat.objects
                .filter(statut='actif', date_fin__lte=dans_30j)
                .count()
            ),
            'clients_critiques': Client.objects.filter(score_risque__gte=75).count(),
            'nouveaux_clients_mois': (
                Client.objects
                .filter(date_inscription__gte=debut_mois)
                .count()
            ),
        })


class EvolutionCAView(APIView):
    permission_classes = [IsAdminAgentOrDirection]

    def get(self, request):
        nb_mois = int(request.query_params.get('mois', 12))
        now = timezone.now()

        labels = []
        data = []
        mois_fr = [
            '', 'Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Juin',
            'Juil', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc',
        ]

        for i in range(nb_mois - 1, -1, -1):
            dt = now - timedelta(days=i * 30)
            mois = dt.month
            annee = dt.year
            debut = dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            if mois == 12:
                fin = debut.replace(year=annee + 1, month=1)
            else:
                fin = debut.replace(month=mois + 1)

            total = (
                Paiement.objects
                .filter(statut='validé', date_paiement__gte=debut, date_paiement__lt=fin)
                .aggregate(total=Sum('montant_verse'))['total']
                or Decimal('0')
            )
            labels.append(f'{mois_fr[mois]} {annee}')
            data.append(total)

        return Response({'labels': labels, 'data': data})


class RepartitionRisqueView(APIView):
    permission_classes = [IsAdminAgentOrDirection]

    def get(self, request):
        clients = Client.objects.all()
        total = clients.count()

        sain = clients.filter(score_risque__lte=30).count()
        surveiller = clients.filter(score_risque__gt=30, score_risque__lte=60).count()
        risque = clients.filter(score_risque__gt=60, score_risque__lte=74).count()
        critique = clients.filter(score_risque__gt=74).count()

        counts = [sain, surveiller, risque, critique]
        percentages = [
            round(c / total * 100, 1) if total > 0 else 0
            for c in counts
        ]

        return Response({
            'labels': ['Sain', 'À surveiller', 'À risque', 'Critique'],
            'data': counts,
            'percentages': percentages,
        })


class AlertesView(APIView):
    permission_classes = [IsAdminAgentOrDirection]

    def get(self, request):
        clients = (
            Client.objects
            .select_related('user')
            .filter(score_risque__gte=75)
            .order_by('-score_risque')[:10]
        )
        alertes = []
        for c in clients:
            contrats_actifs = c.contrats.filter(statut='actif')
            dette = (
                Paiement.objects
                .filter(contrat__client=c, statut='en_attente')
                .aggregate(total=Sum('montant_verse'))['total']
                or Decimal('0')
            )
            alertes.append({
                'client_id': c.id,
                'client_nom': c.user.get_full_name(),
                'score_risque': c.score_risque,
                'niveau': 'Critique',
                'contrats_actifs': contrats_actifs.count(),
                'dette_totale': dette,
                'derniere_alerte': timezone.now().date().isoformat(),
            })

        return Response({'alertes': alertes})


class ContratsExpirantView(APIView):
    permission_classes = [IsAdminAgentOrDirection]

    def get(self, request):
        jours = int(request.query_params.get('jours', 30))
        today = timezone.now().date()
        limite = today + timedelta(days=jours)

        contrats = (
            Contrat.objects
            .select_related('client__user', 'type_assurance')
            .filter(statut='actif', date_fin__gte=today, date_fin__lte=limite)
            .order_by('date_fin')
        )

        data = [
            {
                'id': c.id,
                'numero': c.numero,
                'client_nom': c.client.user.get_full_name(),
                'client_telephone': c.client.telephone,
                'type_assurance': c.type_assurance.label,
                'date_fin': c.date_fin.isoformat(),
                'jours_restants': (c.date_fin - today).days,
                'montant_total': c.montant_total,
            }
            for c in contrats
        ]

        return Response({'contrats': data, 'total': len(data)})


class TriggerCronView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request):
        from apps.paiements.cron import recalcul_score_mensuel
        recalcul_score_mensuel()
        return Response({
            'message': 'Recalcul score déclenché',
            'timestamp': timezone.now().isoformat(),
        })


class RapportMensuelView(APIView):
    permission_classes = [IsAdminOrDirection]

    def get(self, request):
        from apps.analytics.pdf import generate_rapport_mensuel

        now = timezone.now()
        annee = int(request.query_params.get('annee', now.year))
        mois = int(request.query_params.get('mois', now.month))
        pdf_buffer = generate_rapport_mensuel(annee, mois)
        filename = f"rapport_mensuel_{annee}_{mois:02d}.pdf"
        return FileResponse(
            pdf_buffer,
            content_type='application/pdf',
            filename=filename,
            as_attachment=True,
        )
