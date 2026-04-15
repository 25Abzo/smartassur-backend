from rest_framework import serializers

from apps.demandes.models import DemandeClient


class DemandeSerializer(serializers.ModelSerializer):
    client_nom = serializers.CharField(source='client.user.get_full_name', read_only=True)
    contrat_numero = serializers.CharField(source='contrat.numero', read_only=True, default=None)
    traite_par_nom = serializers.SerializerMethodField()

    class Meta:
        model = DemandeClient
        fields = [
            'id', 'client', 'client_nom', 'contrat', 'contrat_numero',
            'type_demande', 'description', 'statut', 'created_at',
            'traite_par', 'traite_par_nom', 'traite_le',
        ]
        read_only_fields = ['id', 'created_at', 'traite_par', 'traite_le']

    def get_traite_par_nom(self, obj):
        if obj.traite_par:
            return f'{obj.traite_par.first_name} {obj.traite_par.last_name}'
        return None


class DemandeCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DemandeClient
        fields = ['contrat', 'type_demande', 'description']

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user.client_profile
        return super().create(validated_data)
