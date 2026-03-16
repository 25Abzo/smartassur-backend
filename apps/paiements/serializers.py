from django.utils import timezone
from rest_framework import serializers

from apps.paiements.models import Paiement


class PaiementSerializer(serializers.ModelSerializer):
    contrat_numero = serializers.CharField(source='contrat.numero', read_only=True)
    client_nom = serializers.CharField(source='contrat.client.user.get_full_name', read_only=True)
    created_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Paiement
        fields = [
            'id', 'contrat', 'contrat_numero', 'client_nom',
            'montant_verse', 'date_paiement', 'methode',
            'statut', 'jours_retard', 'notes',
            'created_by', 'created_at',
        ]
        read_only_fields = [
            'id', 'date_paiement', 'jours_retard',
            'created_by', 'created_at',
        ]


class PaiementCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Paiement
        fields = ['contrat', 'montant_verse', 'methode', 'notes']

    def create(self, validated_data):
        contrat = validated_data['contrat']
        today = timezone.now().date()
        delta = (today - contrat.date_fin).days
        validated_data['jours_retard'] = max(delta, 0)
        validated_data['statut'] = 'validé'
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)
