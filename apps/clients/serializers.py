from django.db import transaction
from rest_framework import serializers

from apps.clients.models import Client
from apps.users.models import User


class ClientSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = Client
        fields = [
            'id', 'first_name', 'last_name', 'email',
            'telephone', 'adresse', 'date_naissance',
            'numero_piece', 'date_inscription', 'score_risque',
            'portail_actif',
        ]
        read_only_fields = ['id', 'date_inscription', 'score_risque']


class ClientCreateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    telephone = serializers.CharField(max_length=20)
    adresse = serializers.CharField(required=False, allow_blank=True, default='')
    date_naissance = serializers.DateField(required=False, allow_null=True, default=None)
    numero_piece = serializers.CharField(max_length=50)

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Un utilisateur avec cet email existe déjà.")
        return value

    def validate_numero_piece(self, value):
        if Client.objects.filter(numero_piece=value).exists():
            raise serializers.ValidationError("Ce numéro de pièce existe déjà.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            role='client',
        )
        client = Client.objects.create(
            user=user,
            telephone=validated_data['telephone'],
            adresse=validated_data.get('adresse', ''),
            date_naissance=validated_data.get('date_naissance'),
            numero_piece=validated_data['numero_piece'],
        )
        return client
