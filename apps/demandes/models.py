from django.conf import settings
from django.db import models


class DemandeClient(models.Model):

    class TypeDemande(models.TextChoices):
        RESILIATION  = 'résiliation',  'Résiliation'
        MODIFICATION = 'modification', 'Modification'
        INFORMATION  = 'information',  'Information'

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        TRAITE     = 'traité',     'Traité'
        REJETE     = 'rejeté',     'Rejeté'

    client = models.ForeignKey(
        'clients.Client', on_delete=models.CASCADE, related_name='demandes'
    )
    contrat = models.ForeignKey(
        'contrats.Contrat', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='demandes'
    )
    type_demande = models.CharField(
        max_length=20, choices=TypeDemande.choices
    )
    description = models.TextField()
    statut = models.CharField(
        max_length=20, choices=Statut.choices, default=Statut.EN_ATTENTE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    traite_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='demandes_traitees'
    )
    traite_le = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'demandes'
        verbose_name = 'Demande client'
        verbose_name_plural = 'Demandes clients'

    def __str__(self):
        return f'{self.type_demande} - {self.client} - {self.statut}'
