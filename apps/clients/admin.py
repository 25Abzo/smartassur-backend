from django.contrib import admin

from apps.clients.models import Client


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('user', 'telephone', 'numero_piece', 'score_risque', 'portail_actif', 'date_inscription')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'numero_piece', 'telephone')
    list_filter = ('portail_actif',)
