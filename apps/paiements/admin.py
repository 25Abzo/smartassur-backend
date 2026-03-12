from django.contrib import admin

from apps.paiements.models import Paiement


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ('id', 'contrat', 'montant_verse', 'methode', 'statut', 'jours_retard', 'date_paiement')
    list_filter = ('statut', 'methode')
    search_fields = ('contrat__numero',)
