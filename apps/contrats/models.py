from django.conf import settings
from django.db import models
from django.utils import timezone


class TypeAssurance(models.Model):

    class Periodicite(models.TextChoices):
        MENSUEL      = 'mensuel',      'Mensuel'
        TRIMESTRIEL  = 'trimestriel',  'Trimestriel'
        SEMESTRIEL   = 'semestriel',   'Semestriel'
        ANNUEL       = 'annuel',       'Annuel'

    label = models.CharField(max_length=100, unique=True)
    prime_base = models.DecimalField(max_digits=10, decimal_places=2)
    taux_commission = models.DecimalField(max_digits=5, decimal_places=2)
    periodicite = models.CharField(
        max_length=20, choices=Periodicite.choices
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'types_assurance'
        verbose_name = "Type d'assurance"
        verbose_name_plural = "Types d'assurance"

    def __str__(self):
        return self.label


class Contrat(models.Model):

    class Statut(models.TextChoices):
        ACTIF      = 'actif',      'Actif'
        EN_ATTENTE = 'en_attente', 'En attente'
        RESILIE    = 'résilié',    'Résilié'
        EXPIRE     = 'expiré',     'Expiré'

    numero = models.CharField(max_length=20, unique=True, editable=False)
    client = models.ForeignKey(
        'clients.Client', on_delete=models.PROTECT, related_name='contrats'
    )
    type_assurance = models.ForeignKey(
        TypeAssurance, on_delete=models.PROTECT, related_name='contrats'
    )
    montant_total = models.DecimalField(max_digits=10, decimal_places=2)
    date_debut = models.DateField()
    date_fin = models.DateField()
    statut = models.CharField(
        max_length=20, choices=Statut.choices, default=Statut.EN_ATTENTE
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='contrats_crees'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'contrats'
        verbose_name = 'Contrat'
        verbose_name_plural = 'Contrats'

    def __str__(self):
        return self.numero

    def save(self, *args, **kwargs):
        if not self.numero:
            year = timezone.now().year
            last = (
                Contrat.objects
                .filter(numero__startswith=f'CTR-{year}-')
                .order_by('-numero')
                .first()
            )
            if last:
                seq = int(last.numero.split('-')[-1]) + 1
            else:
                seq = 1
            self.numero = f'CTR-{year}-{seq:05d}'
        super().save(*args, **kwargs)
