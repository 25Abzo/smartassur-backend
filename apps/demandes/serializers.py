from rest_framework import serializers

from apps.demandes.models import DemandeClient


class DemandeSerializer(serializers.ModelSerializer):
    traite_par = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = DemandeClient
        fields = [
            'id', 'client', 'contrat', 'type_demande',
            'description', 'statut', 'created_at',
            'traite_par', 'traite_le',
        ]
        read_only_fields = ['id', 'created_at', 'traite_par', 'traite_le']


class DemandeCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DemandeClient
        fields = ['contrat', 'type_demande', 'description']

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user.client_profile
        return super().create(validated_data)
