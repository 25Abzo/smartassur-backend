from decimal import Decimal

from django.utils import timezone


def calculate_score(client):
    from apps.paiements.models import Paiement

    now = timezone.now()
    twelve_months_ago = now - timezone.timedelta(days=365)

    paiements = Paiement.objects.filter(
        contrat__client=client,
        date_paiement__gte=twelve_months_ago,
    )

    n_retards = paiements.filter(jours_retard__gt=0).count()

    dette = paiements.filter(
        statut=Paiement.Statut.EN_ATTENTE
    ).aggregate(total=models_sum('montant_verse'))['total'] or Decimal('0')

    montant_total = client.contrats.filter(
        statut='actif'
    ).aggregate(total=models_sum('montant_total'))['total'] or Decimal('0')

    anciennete = now - client.date_inscription
    annees = Decimal(str(anciennete.days / 365))

    if montant_total > 0:
        ratio_dette = dette / montant_total * Decimal('40')
    else:
        ratio_dette = Decimal('0')

    score = (Decimal(n_retards) * Decimal('15')) + ratio_dette - (annees * Decimal('2'))
    score = max(score, Decimal('0'))

    if score <= 30:
        niveau = 'Sain'
    elif score <= 60:
        niveau = 'À surveiller'
    elif score <= 74:
        niveau = 'À risque'
    else:
        niveau = 'Critique'

    return score, niveau


def models_sum(field):
    from django.db.models import Sum
    return Sum(field)
