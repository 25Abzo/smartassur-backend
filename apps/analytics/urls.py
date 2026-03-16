from django.urls import path

from apps.analytics.views import (
    AlertesView,
    ContratsExpirantView,
    EvolutionCAView,
    KPIsView,
    RepartitionRisqueView,
)

urlpatterns = [
    path('kpis/', KPIsView.as_view(), name='kpis'),
    path('evolution-ca/', EvolutionCAView.as_view(), name='evolution-ca'),
    path('repartition-risque/', RepartitionRisqueView.as_view(), name='repartition-risque'),
    path('alertes/', AlertesView.as_view(), name='alertes'),
    path('contrats-expirant/', ContratsExpirantView.as_view(), name='contrats-expirant'),
]
