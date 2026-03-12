from django.contrib import admin

from apps.contrats.models import TypeAssurance, Contrat


@admin.register(TypeAssurance)
class TypeAssuranceAdmin(admin.ModelAdmin):
    list_display = ('label', 'prime_base', 'taux_commission', 'periodicite', 'is_active')
    list_filter = ('periodicite', 'is_active')


@admin.register(Contrat)
class ContratAdmin(admin.ModelAdmin):
    list_display = ('numero', 'client', 'type_assurance', 'montant_total', 'statut', 'date_debut', 'date_fin')
    list_filter = ('statut', 'type_assurance')
    search_fields = ('numero', 'client__user__email')
