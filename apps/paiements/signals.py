from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.paiements.models import Paiement
from apps.paiements.score import calculate_score


@receiver(post_save, sender=Paiement)
def update_client_score(sender, instance, **kwargs):
    client = instance.contrat.client
    score, _niveau = calculate_score(client)
    client.score_risque = score
    client.save(update_fields=['score_risque'])
