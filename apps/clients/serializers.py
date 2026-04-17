import os

from django.db import transaction
from rest_framework import serializers

from apps.clients.models import Client
from apps.users.models import User


class ClientSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    photo = serializers.ImageField(read_only=True)

    class Meta:
        model = Client
        fields = [
            'id', 'first_name', 'last_name', 'email',
            'telephone', 'adresse', 'date_naissance',
            'numero_piece', 'date_inscription', 'score_risque',
            'portail_actif', 'photo',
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
    photo = serializers.ImageField(required=False, allow_null=True, default=None)

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Un utilisateur avec cet email existe déjà.")
        return value

    def validate_numero_piece(self, value):
        if Client.objects.filter(numero_piece=value).exists():
            raise serializers.ValidationError("Ce numéro de pièce existe déjà.")
        return value

    def validate_photo(self, value):
        if value is None:
            return value

        # Taille max : 2MB
        if value.size > 2 * 1024 * 1024:
            raise serializers.ValidationError(
                "La photo ne doit pas dépasser 2MB."
            )

        # Vérifier l'extension
        ext = os.path.splitext(value.name)[1].lower()
        allowed_exts = ['.jpg', '.jpeg', '.png', '.webp']
        if ext not in allowed_exts:
            raise serializers.ValidationError(
                "Extension non autorisée. "
                "Utilisez JPEG, PNG ou WebP."
            )

        # Vérifier le vrai type MIME si python-magic disponible
        try:
            import magic
            file_content = value.read(1024)
            value.seek(0)
            mime = magic.from_buffer(file_content, mime=True)
            allowed_mimes = ['image/jpeg', 'image/png', 'image/webp']
            if mime not in allowed_mimes:
                raise serializers.ValidationError(
                    f"Type de fichier non autorisé ({mime}). "
                    "Seuls JPEG, PNG et WebP sont acceptés."
                )
        except ImportError:
            pass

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
            photo=validated_data.get('photo'),
        )
        return client
