import os

from django.core.management.base import BaseCommand

from apps.users.models import User


class Command(BaseCommand):
    help = 'Créer un superuser admin par défaut'

    def handle(self, *args, **kwargs):
        email = os.environ.get('ADMIN_EMAIL', 'admin@smartassur.sn')
        password = os.environ.get('ADMIN_PASSWORD', 'SmartAssur@2026')

        if not User.objects.filter(email=email).exists():
            User.objects.create_superuser(
                email=email,
                password=password,
                first_name='Admin',
                last_name='SmartAssur',
                role='admin',
            )
            self.stdout.write(
                self.style.SUCCESS(f'Admin créé : {email}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Admin existe déjà : {email}')
            )
