from django.conf import settings
from django.db import models


class Paiement(models.Model):

    class Methode(models.TextChoices):
        ESPECES      = 'espèces',      'Espèces'
        VIREMENT     = 'virement',     'Virement'
        CHEQUE       = 'chèque',       'Chèque'
        WAVE         = 'wave',         'Wave'
        ORANGE_MONEY = 'orange_money', 'Orange Money'

    class Statut(models.TextChoices):
        VALIDE     = 'validé',     'Validé'
        EN_ATTENTE = 'en_attente', 'En attente'
        REJETE     = 'rejeté',     'Rejeté'

    contrat = models.ForeignKey(
        'contrats.Contrat', on_delete=models.PROTECT, related_name='paiements'
    )
    montant_verse = models.DecimalField(max_digits=10, decimal_places=2)
    date_paiement = models.DateTimeField(auto_now_add=True)
    methode = models.CharField(max_length=20, choices=Methode.choices)
    statut = models.CharField(
        max_length=20, choices=Statut.choices, default=Statut.EN_ATTENTE
    )
    jours_retard = models.IntegerField(default=0)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='paiements_crees'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'paiements'
        verbose_name = 'Paiement'
        verbose_name_plural = 'Paiements'

    def __str__(self):
        return f'Paiement {self.id} - {self.contrat.numero}'
