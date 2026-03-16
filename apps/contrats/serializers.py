from rest_framework import serializers

from apps.contrats.models import Contrat, TypeAssurance


class TypeAssuranceSerializer(serializers.ModelSerializer):
    class Meta:
        model = TypeAssurance
        fields = '__all__'


class ContratSerializer(serializers.ModelSerializer):
    client_nom = serializers.CharField(source='client.user.get_full_name', read_only=True)
    type_assurance_label = serializers.CharField(source='type_assurance.label', read_only=True)
    created_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Contrat
        fields = [
            'id', 'numero', 'client', 'client_nom',
            'type_assurance', 'type_assurance_label',
            'montant_total', 'date_debut', 'date_fin',
            'statut', 'created_by', 'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'numero', 'montant_total',
            'created_by', 'created_at', 'updated_at',
        ]


class ContratCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contrat
        fields = ['client', 'type_assurance', 'date_debut', 'date_fin']

    def create(self, validated_data):
        validated_data['montant_total'] = validated_data['type_assurance'].prime_base
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)
