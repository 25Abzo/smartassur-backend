from django.conf import settings
from django.db import models


class Client(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='client_profile'
    )
    telephone = models.CharField(max_length=20)
    adresse = models.TextField(blank=True)
    date_naissance = models.DateField(null=True, blank=True)
    numero_piece = models.CharField(max_length=50, unique=True)
    date_inscription = models.DateTimeField(auto_now_add=True)
    score_risque = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    portail_actif = models.BooleanField(default=False)
    photo = models.ImageField(
        upload_to='clients/photos/',
        null=True,
        blank=True,
        verbose_name='Photo du client',
    )

    class Meta:
        db_table = 'clients'
        verbose_name = 'Client'
        verbose_name_plural = 'Clients'

    def __str__(self):
        return self.user.get_full_name()
