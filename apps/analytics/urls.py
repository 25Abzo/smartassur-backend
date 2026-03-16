from django.urls import path

from apps.analytics.views import (
    AlertesView,
    ContratsExpirantView,
    EvolutionCAView,
    KPIsView,
    RapportMensuelView,
    RepartitionRisqueView,
    TriggerCronView,
)

urlpatterns = [
    path('kpis/', KPIsView.as_view(), name='kpis'),
    path('evolution-ca/', EvolutionCAView.as_view(), name='evolution-ca'),
    path('repartition-risque/', RepartitionRisqueView.as_view(), name='repartition-risque'),
    path('alertes/', AlertesView.as_view(), name='alertes'),
    path('contrats-expirant/', ContratsExpirantView.as_view(), name='contrats-expirant'),
    path('rapport-mensuel/', RapportMensuelView.as_view(), name='rapport-mensuel'),
    path('trigger-cron/', TriggerCronView.as_view(), name='trigger-cron'),
]
