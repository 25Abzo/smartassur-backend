from datetime import datetime


def recalcul_score_mensuel():
    from apps.clients.models import Client
    from apps.paiements.score import calculate_score
    from apps.users.audit import log_action

    clients_actifs = Client.objects.filter(
        user__is_active=True,
    ).select_related('user')

    updated = 0
    errors = 0

    for client in clients_actifs:
        try:
            score, niveau = calculate_score(client)
            client.score_risque = score
            client.save(update_fields=['score_risque'])
            updated += 1
        except Exception:
            errors += 1
            continue

    log_action(
        user=None,
        action='update',
        entity_type='CRON_Score',
        entity_id=None,
        details={
            'updated': updated,
            'errors': errors,
            'timestamp': str(datetime.now()),
        },
    )

    print(f'Score recalcule : {updated} clients OK, {errors} erreurs')


def verifier_contrats_expires():
    from apps.contrats.models import Contrat
    from django.utils import timezone

    aujourd_hui = timezone.now().date()

    contrats_expires = Contrat.objects.filter(
        date_fin__lt=aujourd_hui,
        statut='actif',
    )

    count = contrats_expires.update(statut='expiré')
    print(f'{count} contrats passes en statut expire')
