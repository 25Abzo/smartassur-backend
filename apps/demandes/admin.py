from django.contrib import admin

from apps.demandes.models import DemandeClient


@admin.register(DemandeClient)
class DemandeClientAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'type_demande', 'statut', 'created_at', 'traite_par', 'traite_le')
    list_filter = ('type_demande', 'statut')
    search_fields = ('client__user__email', 'description')
